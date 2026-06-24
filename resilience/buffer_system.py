"""
Buffer System - Onboard data buffering during communication loss
"""

import time
from collections import deque
from typing import Dict, List, Any


class BufferSystem:
    """
    Buffers telemetry and mission data during communication loss
    """
    
    def __init__(self, max_size: int = 1000):
        self.buffer = deque(maxlen=max_size)
        self.max_size = max_size
        self.is_buffering = False
        self.buffer_start_time = None
        self.bytes_buffered = 0
        
    def store(self, data: Any):
        """
        Store data in buffer
        """
        self.buffer.append({
            'timestamp': time.time(),
            'data': data
        })
        self.bytes_buffered += len(str(data))
        
        if not self.is_buffering:
            self.is_buffering = True
            self.buffer_start_time = time.time()
            
    def retrieve(self) -> List[Any]:
        """
        Retrieve all buffered data
        """
        data = list(self.buffer)
        self.clear()
        return data
        
    def clear(self):
        """
        Clear the buffer
        """
        self.buffer.clear()
        self.is_buffering = False
        self.buffer_start_time = None
        self.bytes_buffered = 0
        
    def get_status(self) -> Dict:
        """
        Get buffer status
        """
        return {
            'size': len(self.buffer),
            'max_size': self.max_size,
            'is_buffering': self.is_buffering,
            'buffer_duration': time.time() - self.buffer_start_time if self.buffer_start_time else 0,
            'bytes_buffered': self.bytes_buffered,
            'utilization': len(self.buffer) / self.max_size
        }
        
    def is_full(self) -> bool:
        """
        Check if buffer is full
        """
        return len(self.buffer) >= self.max_size
        
    def sync(self, target_drone) -> int:
        """
        Sync buffered data with another drone
        """
        data = self.retrieve()
        if data:
            # In real implementation, would send data
            return len(data)
        return 0