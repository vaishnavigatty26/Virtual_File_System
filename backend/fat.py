class FAT:
    """File Allocation Table - manages block allocation"""
    
    def __init__(self, total_blocks=256):
        """
        Initialize FAT
        Args:
            total_blocks: Total number of blocks (default 256 = 1MB)
        """
        self.total_blocks = total_blocks
        self.free_blocks = list(range(total_blocks))  # All blocks start free
        self.file_blocks = {}  # {file_id: [block_ids]}
    
    def allocate(self, file_id, num_blocks):
        """
        Allocate blocks for a file
        Args:
            file_id: ID of the file
            num_blocks: How many blocks needed
        Returns:
            List of allocated block IDs, or None if not enough space
        """
        # Check if enough free blocks
        if len(self.free_blocks) < num_blocks:
            return None
        
        # Take blocks from free list
        allocated = []
        for _ in range(num_blocks):
            block_id = self.free_blocks.pop(0)  # Take first free block
            allocated.append(block_id)
        
        # Remember which file owns these blocks
        if file_id not in self.file_blocks:
            self.file_blocks[file_id] = []
        self.file_blocks[file_id].extend(allocated)
        
        return allocated
    
    def deallocate(self, file_id):
        """
        Free all blocks used by a file
        Args:
            file_id: ID of the file
        """
        if file_id not in self.file_blocks:
            return
        
        # Get blocks used by this file
        blocks = self.file_blocks[file_id]
        
        # Return them to free list
        self.free_blocks.extend(blocks)
        self.free_blocks.sort()
        
        # Remove from file_blocks
        del self.file_blocks[file_id]
    
    def get_stats(self):
        """
        Get storage statistics
        Returns:
            Dictionary with storage info
        """
        used = self.total_blocks - len(self.free_blocks)
        free = len(self.free_blocks)
        percentage = int((used / self.total_blocks) * 100) if self.total_blocks > 0 else 0
        
        return {
            'total': self.total_blocks,
            'used': used,
            'free': free,
            'percentage': percentage
        }
    
    def __repr__(self):
        stats = self.get_stats()
        return f"FAT(Total:{stats['total']}, Used:{stats['used']}, Free:{stats['free']})"


# Quick test
if __name__ == "__main__":
    print("Testing FAT class...")
    
    # Create FAT with 20 blocks for testing
    fat = FAT(total_blocks=20)
    print(f"Initial: {fat}")
    
    # Allocate blocks for file 1
    blocks1 = fat.allocate(file_id=1, num_blocks=5)
    print(f"Allocated for file 1: {blocks1}")
    print(f"After allocation: {fat}")
    
    # Allocate blocks for file 2
    blocks2 = fat.allocate(file_id=2, num_blocks=3)
    print(f"Allocated for file 2: {blocks2}")
    print(f"After allocation: {fat}")
    
    # Deallocate file 1
    fat.deallocate(file_id=1)
    print(f"After deallocating file 1: {fat}")
    
    # Get stats
    stats = fat.get_stats()
    print(f"Stats: {stats}")
    
    print("✅ FAT test passed!")
