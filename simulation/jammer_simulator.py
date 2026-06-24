"""
Jammer Simulator - Simulates jamming attacks
"""

import random
import time
from typing import Dict


class Jammer:
    """
    Simulates various jamming attacks
    """
    
    def __init__(self, power: float = 0.8, frequency: float = 2.4):
        self.power = power
        self.frequency = frequency
        self.is_active = False
        self.attack_start = None
        self.attack_duration = 0
        self.attack_type = 'continuous'
        self.attack_pattern = None
        
    def start_attack(self, duration: float = None, pattern: str = 'continuous'):
        """
        Start jamming attack
        """
        self.is_active = True
        self.attack_start = time.time()
        self.attack_type = pattern
        self.attack_duration = duration if duration else float('inf')
        print(f"[Jammer] Attack started: {pattern}, power={self.power}")
        
    def stop_attack(self):
        """
        Stop jamming attack
        """
        self.is_active = False
        self.attack_start = None
        print("[Jammer] Attack stopped")
        
    def get_current_power(self) -> float:
        """
        Get current jamming power (varies based on pattern)
        """
        if not self.is_active:
            return 0
            
        if self.attack_type == 'continuous':
            return self.power
            
        elif self.attack_type == 'burst':
            # Burst pattern
            cycle_time = time.time() % 2  # 2 second cycle
            if cycle_time < 1:
                return self.power * 1.2
            else:
                return self.power * 0.3
                
        elif self.attack_type == 'sweep':
            # Sweep pattern - varies frequency and power
            return self.power * (0.5 + 0.5 * abs(time.time() % 1))
            
        return self.power
        
    def check_active(self) -> bool:
        """
        Check if attack is still active
        """
        if not self.is_active:
            return False
            
        # Check duration
        if self.attack_duration == float('inf'):
            return True
            
        elapsed = time.time() - self.attack_start
        if elapsed >= self.attack_duration:
            self.stop_attack()
            return False
            
        return True
        
    def get_status(self) -> Dict:
        """
        Get jammer status
        """
        return {
            'active': self.is_active,
            'power': self.get_current_power(),
            'frequency': self.frequency,
            'type': self.attack_type,
            'duration_elapsed': time.time() - self.attack_start if self.attack_start else 0,
            'duration_remaining': self.attack_duration - (time.time() - self.attack_start) if self.attack_start and self.attack_duration != float('inf') else float('inf')
        }