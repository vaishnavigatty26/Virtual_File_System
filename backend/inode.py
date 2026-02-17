"""
Inode.py - File metadata storage
An Inode is like a file's ID card - it stores information ABOUT the file
"""

from datetime import datetime

class Inode:
    """Stores metadata (information) about a file"""
    
    def __init__(self, file_id, filename):
        """
        Create a new inode (file information card)
        
        Args:
            file_id: Unique ID number for this file
            filename: Name of the file (like "test.txt")
        """
        self.file_id = file_id
        self.filename = filename
        self.size = 0
        self.block_ids = []
        self.created_at = datetime.now()
        self.modified_at = datetime.now()
        
        # Permissions
        self.can_read = True
        self.can_write = True
    
    def add_block(self, block_id):
        """Add a block to this file"""
        if block_id not in self.block_ids:
            self.block_ids.append(block_id)
    
    def remove_all_blocks(self):
        """Remove all blocks from this file"""
        self.block_ids = []
    
    def update_timestamp(self):
        """Update the 'last modified' time to right now"""
        self.modified_at = datetime.now()
    
    def get_info(self):
        """Get file information as dictionary"""
        return {
            'filename': self.filename,
            'type': 'file',
            'size': self.size,
            'blocks': len(self.block_ids),
            'created': self.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            'modified': self.modified_at.strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def __repr__(self):
        """How to display this inode when printed"""
        return f"Inode('{self.filename}', {self.size}B, {len(self.block_ids)} blocks)"


# Quick test
if __name__ == "__main__":
    print("\nTesting Inode class...")
    
    inode = Inode(1, "test.txt")
    print(f"Created: {inode}")
    
    inode.add_block(5)
    inode.add_block(10)
    inode.size = 12000
    print(f"After adding blocks: {inode}")
    
    info = inode.get_info()
    print(f"Info: {info}")
    
    print("\n✅ Inode test passed!\n")
