"""
Fallback Manager - Manages autonomous fallback operation
"""

import time
from typing import Dict


class FallbackManager:
    """
    Manages autonomous operation during communication loss
    """
    
    def __init__(self):
        self.fallback_active = False
        self.fallback_start_time = None
        self.fallback_duration = 0
        self.mission_status = {}
        
    def activate_fallback(self, drone):
        """
        Activate fallback mode for a drone
        """
        if not self.fallback_active:
            self.fallback_active = True
            self.fallback_start_time = time.time()
            drone.state = 'FALLBACK'
            drone.mission_local = True
            
            # Set autonomous behavior
            drone.local_decision_making = True
            
            print(f"[Fallback] Node {drone.node_id} entered fallback mode")
            
    def deactivate_fallback(self, drone):
        """
        Deactivate fallback mode
        """
        self.fallback_active = False
        self.fallback_start_time = None
        drone.state = 'ACTIVE'
        drone.mission_local = False
        drone.local_decision_making = False
        
    def get_fallback_status(self) -> Dict:
        """
        Get current fallback status
        """
        current_time = time.time()
        if self.fallback_active and self.fallback_start_time:
            self.fallback_duration = current_time - self.fallback_start_time
            
        return {
            'active': self.fallback_active,
            'duration': self.fallback_duration,
            'start_time': self.fallback_start_time,
            'mission_status': self.mission_status
        }
        
    def update_mission_status(self, status: Dict):
        """
        Update mission status during fallback
        """
        self.mission_status.update(status)