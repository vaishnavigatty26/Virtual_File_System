


class Block:
    """A single 4KB storage block"""
    
    def __init__(self, block_id, size=4096):
        """
        Initialize a block
        Args:
            block_id: Unique ID for this block
            size: Size in bytes (default 4KB)
        """
        self.block_id = block_id
        self.size = size
        self.data = bytearray(size)  # Empty space of 4KB
        self.is_free = True
        
    def write_data(self, data, offset=0):
        """
        Write data to this block
        Args:
            data: Data to write (bytes)
            offset: Where to start writing
        Returns:
            Number of bytes written
        """
        # Convert string to bytes if needed
        if isinstance(data, str):
            data = data.encode('utf-8')
            
        # Check if data fits
        available = self.size - offset
        if len(data) > available:
            data = data[:available]  # Truncate if too large
            
        # Write the data
        end_pos = offset + len(data)
        self.data[offset:end_pos] = data
        
        return len(data)
    
    def read_data(self, length=None, offset=0):
        """
        Read data from this block
        Args:
            length: How many bytes to read (None = all)
            offset: Where to start reading
        Returns:
            Data as bytes
        """
        if length is None:
            return bytes(self.data[offset:])
        else:
            return bytes(self.data[offset:offset + length])
    
    def clear(self):
        """Erase all data in this block"""
        self.data = bytearray(self.size)
        self.is_free = True
    
    def __repr__(self):
        status = "FREE" if self.is_free else "USED"
        return f"Block({self.block_id}, {status})"


# Quick test
if __name__ == "__main__":
    print("Testing Block class...")
    
    # Create a block
    block = Block(0)
    print(f"Created: {block}")
    
    # Write data
    block.write_data("Hello, World!")
    block.is_free = False
    print(f"After write: {block}")
    
    # Read data
    data = block.read_data()
    print(f"Data: {data[:13].decode()}")
    
    # Clear block
    block.clear()
    print(f"After clear: {block}")
    
    print("✅ Block test passed!")

