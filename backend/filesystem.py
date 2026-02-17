import pickle
import os

# Safe imports (GUI / TUI compatible)
try:
    from backend.block import Block
    from backend.inode import Inode
    from backend.fat import FAT
except ModuleNotFoundError:
    from block import Block
    from inode import Inode
    from fat import FAT


class FileSystem:
    """Virtual File System Manager with Persistence"""

    def __init__(self, storage_size_mb=1):
        # ================= STORAGE CONFIG =================
        self.block_size = 4096  # 4KB
        self.storage_size = storage_size_mb * 1024 * 1024
        self.total_blocks = self.storage_size // self.block_size

        # ================= CORE STRUCTURES =================
        self.blocks = [Block(i) for i in range(self.total_blocks)]
        self.fat = FAT(self.total_blocks)
        self.inodes = {}
        self.next_file_id = 1

        # ================= PERSISTENCE FILE =================
        self.state_file = os.path.join(
            os.path.dirname(__file__),
            "filesystem_state.pkl"
        )

        # Load saved state (shared by GUI & TUI)
        self.load_state()
        print("📦 USING STATE FILE:", self.state_file)

        print("✅ Virtual File System Initialized")

    # ===================== PERSISTENCE =====================

    def save_state(self):
        with open(self.state_file, "wb") as f:
            pickle.dump({
                "blocks": self.blocks,
                "fat": self.fat,
                "inodes": self.inodes,
                "next_file_id": self.next_file_id
            }, f)

    def load_state(self):
        if os.path.exists(self.state_file):
            with open(self.state_file, "rb") as f:
                data = pickle.load(f)
                self.blocks = data["blocks"]
                self.fat = data["fat"]
                self.inodes = data["inodes"]
                self.next_file_id = data["next_file_id"]

    # ===================== FILE OPERATIONS =====================

    def create_file(self, filename):
        if not filename or len(filename) > 255:
            return False, "Invalid filename"

        if filename in self.inodes:
            return False, "File already exists"

        inode = Inode(self.next_file_id, filename)
        inode.can_read = True
        inode.can_write = True

        self.inodes[filename] = inode
        self.next_file_id += 1

        self.save_state()
        return True, f"File '{filename}' created"

    def write_file(self, filename, data):
        if filename not in self.inodes:
            return False, "File not found"

        inode = self.inodes[filename]

        if not inode.can_write:
            return False, "Write permission denied"

        if isinstance(data, str):
            data = data.encode("utf-8")

        size = len(data)
        blocks_needed = (size + self.block_size - 1) // self.block_size

        # Clear old blocks
        if inode.block_ids:
            self.fat.deallocate(inode.file_id)
            for b in inode.block_ids:
                self.blocks[b].clear()
            inode.remove_all_blocks()

        allocated = self.fat.allocate(inode.file_id, blocks_needed)
        if allocated is None:
            return False, "Not enough space"

        offset = 0
        for b in allocated:
            self.blocks[b].write_data(data[offset:offset + self.block_size])
            self.blocks[b].is_free = False
            inode.add_block(b)
            offset += self.block_size

        inode.size = size
        inode.update_timestamp()

        self.save_state()
        return True, f"Wrote {size} bytes to '{filename}'"

    def read_file(self, filename):
        if filename not in self.inodes:
            return False, "File not found"

        inode = self.inodes[filename]

        if not inode.can_read:
            return False, "Read permission denied"

        data = bytearray()
        for b in inode.block_ids:
            data.extend(self.blocks[b].read_data())

        return True, bytes(data[:inode.size])

    def delete_file(self, filename):
        if filename not in self.inodes:
            return False, "File not found"

        inode = self.inodes[filename]

        self.fat.deallocate(inode.file_id)
        for b in inode.block_ids:
            self.blocks[b].clear()

        del self.inodes[filename]

        self.save_state()
        return True, f"File '{filename}' deleted"

    def rename_file(self, old_name, new_name):
        if old_name not in self.inodes:
            return False, "Original file not found"

        if not new_name or len(new_name) > 255:
            return False, "Invalid new filename"

        if new_name in self.inodes:
            return False, "File already exists"

        inode = self.inodes[old_name]
        inode.filename = new_name

        self.inodes[new_name] = inode
        del self.inodes[old_name]

        self.save_state()
        return True, f"Renamed '{old_name}' to '{new_name}'"

    # ===================== GUI / TUI COMPATIBILITY =====================

    def list_files(self):
        return [inode.get_info() for inode in self.inodes.values()]

    def list_current_directory(self):
        """GUI compatibility (flat file system)"""
        return self.list_files()

    def get_current_path(self):
        """GUI compatibility (no folders)"""
        return "/"

    def get_storage_stats(self):
        stats = self.fat.get_stats()
        return {
            "total_files": len(self.inodes),
            "total_bytes": self.storage_size,
            "used_bytes": stats["used"] * self.block_size,
            "free_bytes": stats["free"] * self.block_size,
            "total_blocks": stats["total"],
            "used_blocks": stats["used"],
            "free_blocks": stats["free"],
            "usage_percentage": stats["percentage"],
        }


# ===================== BACKEND TEST =====================
if __name__ == "__main__":
    fs = FileSystem()
    print(fs.create_file("test.txt"))
    print(fs.write_file("test.txt", "Hello World"))
    print(fs.rename_file("test.txt", "demo.txt"))
    print(fs.read_file("demo.txt"))
    print(fs.list_files())

