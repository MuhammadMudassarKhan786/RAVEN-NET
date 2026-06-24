"""
Reconnect Engine - Automatic reconnection attempts
"""

import time
import random
from typing import Dict


class ReconnectEngine:
    """
    Handles automatic reconnection attempts
    """
    
    def __init__(self, max_attempts: int = 5, retry_interval: float = 2.0):
        self.max_attempts = max_attempts
        self.retry_interval = retry_interval
        self.attempts = 0
        self.last_attempt = 0
        self.is_reconnecting = False
        self.success_rate = 0
        
    def can_attempt(self) -> bool:
        """
        Check if reconnection attempt is allowed
        """
        if self.attempts >= self.max_attempts:
            return False
            
        current_time = time.time()
        if current_time - self.last_attempt < self.retry_interval:
            return False
            
        return True
        
    def attempt(self, drone) -> bool:
        """
        Attempt to reconnect to the swarm
        """
        if not self.can_attempt():
            return False
            
        self.is_reconnecting = True
        self.attempts += 1
        self.last_attempt = time.time()
        
        # Simulate reconnection attempt
        # In real implementation, would use actual network protocols
        success = random.random() > 0.3  # 70% success rate
        
        if success:
            self.is_reconnecting = False
            self.attempts = 0
            drone.state = 'ACTIVE'
            print(f"[Reconnect] Node {drone.node_id} reconnected successfully")
            return True
            
        print(f"[Reconnect] Node {drone.node_id} reconnect attempt {self.attempts} failed")
        return False
        
    def reset(self):
        """
        Reset reconnection state
        """
        self.attempts = 0
        self.is_reconnecting = False
        
    def get_status(self) -> Dict:
        """
        Get reconnection status
        """
        return {
            'attempts': self.attempts,
            'max_attempts': self.max_attempts,
            'is_reconnecting': self.is_reconnecting,
            'last_attempt': self.last_attempt,
            'success_rate': self.success_rate
        }