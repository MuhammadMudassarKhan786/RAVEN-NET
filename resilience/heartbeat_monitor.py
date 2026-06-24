"""
Heartbeat Monitor - Continuous communication health monitoring
"""

import time
from typing import Dict


class HeartbeatMonitor:
    """
    Monitors communication health through periodic heartbeats
    """
    
    def __init__(self, heartbeat_interval: float = 1.0, timeout: float = 5.0):
        self.heartbeat_interval = heartbeat_interval
        self.timeout = timeout
        self.last_heartbeat = time.time()
        self.heartbeat_status = {}
        self.is_active = True
        self.fallback_triggered = False
        
    def send_heartbeat(self):
        """Send a heartbeat signal"""
        self.last_heartbeat = time.time()
        self.is_active = True
        
    def receive_heartbeat(self, source_id: int):
        """Receive heartbeat from another node"""
        self.heartbeat_status[source_id] = {
            'last_received': time.time(),
            'status': 'alive'
        }
        
    def check(self, current_time: float = None) -> Dict:
        """
        Check heartbeat status
        """
        if current_time is None:
            current_time = time.time()
            
        elapsed = current_time - self.last_heartbeat
        
        status = 'alive'
        if elapsed > self.timeout:
            status = 'timeout'
            self.is_active = False
            self.fallback_triggered = True
            
        return {
            'status': status,
            'elapsed': elapsed,
            'timeout': self.timeout,
            'is_active': self.is_active,
            'fallback_triggered': self.fallback_triggered
        }
        
    def reset(self):
        """Reset heartbeat monitor"""
        self.last_heartbeat = time.time()
        self.is_active = True
        self.fallback_triggered = False
        
    def activate_fallback(self):
        """Activate fallback mode"""
        self.fallback_triggered = True
        self.is_active = False