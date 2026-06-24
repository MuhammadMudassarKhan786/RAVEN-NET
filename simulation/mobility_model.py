"""
Mobility Model - Simulates drone movement
"""

import random
import math
import time
from typing import Tuple, List, Dict


class MobilityModel:
    """
    Simulates drone mobility patterns
    """
    
    def __init__(self, area_size: Tuple[int, int, int] = (1000, 1000, 200)):
        self.area_size = area_size
        self.pattern = 'random_waypoint'
        self.waypoints = []
        self.current_waypoint_index = 0
        
    def move(self, position: Tuple, speed: float, pattern: str = None) -> Tuple:
        """
        Move drone according to mobility pattern
        """
        if pattern:
            self.pattern = pattern
            
        if self.pattern == 'random_waypoint':
            return self._random_waypoint_movement(position, speed)
        elif self.pattern == 'circle':
            return self._circular_movement(position, speed)
        elif self.pattern == 'formation':
            return self._formation_movement(position, speed)
        else:
            return self._random_waypoint_movement(position, speed)
            
    def _random_waypoint_movement(self, position: Tuple, speed: float) -> Tuple:
        """
        Random waypoint mobility pattern
        """
        if not self.waypoints:
            self._generate_waypoints(10)
            
        # Get current waypoint
        if self.current_waypoint_index >= len(self.waypoints):
            self.waypoints = []
            self.current_waypoint_index = 0
            self._generate_waypoints(10)
            
        target = self.waypoints[self.current_waypoint_index]
        
        # Move towards target
        new_position = self._move_towards(position, target, speed)
        
        # Check if reached waypoint
        if self._distance(position, target) < 5:
            self.current_waypoint_index += 1
            
        return new_position
        
    def _circular_movement(self, position: Tuple, speed: float) -> Tuple:
        """
        Circular mobility pattern
        """
        center = (self.area_size[0]/2, self.area_size[1]/2, self.area_size[2]/2)
        radius = 200
        angle = time.time() * speed / 100
        
        return (
            center[0] + radius * math.cos(angle),
            center[1] + radius * math.sin(angle),
            center[2] + 50 * math.sin(angle * 0.5)
        )
        
    def _formation_movement(self, position: Tuple, speed: float) -> Tuple:
        """
        Formation flight pattern
        """
        # Simple V-formation
        v_offset = position[0] % 100
        return (
            position[0] + speed * 0.1,
            position[1] + math.sin(v_offset * 0.05) * 20,
            position[2] + math.sin(v_offset * 0.03) * 10
        )
        
    def _generate_waypoints(self, count: int):
        """Generate random waypoints"""
        for _ in range(count):
            self.waypoints.append((
                random.uniform(0, self.area_size[0]),
                random.uniform(0, self.area_size[1]),
                random.uniform(10, self.area_size[2])
            ))
            
    def _move_towards(self, current: Tuple, target: Tuple, speed: float) -> Tuple:
        """Move towards target at given speed"""
        distance = self._distance(current, target)
        if distance <= speed:
            return target
            
        ratio = speed / distance
        return (
            current[0] + (target[0] - current[0]) * ratio,
            current[1] + (target[1] - current[1]) * ratio,
            current[2] + (target[2] - current[2]) * ratio
        )
        
    def _distance(self, pos1: Tuple, pos2: Tuple) -> float:
        """Calculate distance between two points"""
        return math.sqrt(
            (pos1[0] - pos2[0])**2 +
            (pos1[1] - pos2[1])**2 +
            (pos1[2] - pos2[2])**2
        )