"""
Interference Field - Simulates RF interference environment
"""

import numpy as np
import random
from typing import Tuple, List, Dict


class InterferenceField:
    """
    Simulates RF interference environment
    """
    
    def __init__(self):
        self.noise_level = 0
        self.interference_sources = []
        self.jamming_active = False
        self.jamming_power = 0
        self.background_noise = 10
        
    def add_interference_source(self, position: Tuple, power: float, frequency: float):
        """
        Add an interference source
        """
        self.interference_sources.append({
            'position': position,
            'power': power,
            'frequency': frequency
        })
        
    def activate_jamming(self, power: float = 0.8):
        """
        Activate jamming
        """
        self.jamming_active = True
        self.jamming_power = power
        print(f"[Jamming] Activated with power {power}")
        
    def deactivate_jamming(self):
        """
        Deactivate jamming
        """
        self.jamming_active = False
        self.jamming_power = 0
        print("[Jamming] Deactivated")
        
    def get_signal(self, position: Tuple) -> float:
        """
        Get signal strength at a position
        """
        # Base signal
        signal = 100 - self.background_noise
        
        # Subtract interference from sources
        for source in self.interference_sources:
            distance = self._calculate_distance(position, source['position'])
            if distance < 500:  # Interference range
                interference = source['power'] * (1 - distance / 500)
                signal -= interference * 20
                
        # Add jamming
        if self.jamming_active:
            signal -= self.jamming_power * 50
            
        # Add random noise
        signal += random.gauss(0, 5)
        
        return max(0, min(100, signal))
        
    def _calculate_distance(self, pos1: Tuple, pos2: Tuple) -> float:
        """Calculate Euclidean distance"""
        dx = pos1[0] - pos2[0]
        dy = pos1[1] - pos2[1]
        dz = pos1[2] - pos2[2]
        return np.sqrt(dx*dx + dy*dy + dz*dz)
        
    def get_noise_map(self, resolution: int = 10) -> np.ndarray:
        """
        Generate a noise map of the area
        """
        # Simplified noise map
        noise_map = np.zeros((resolution, resolution))
        for i in range(resolution):
            for j in range(resolution):
                x = i * 1000 / resolution
                y = j * 1000 / resolution
                signal = self.get_signal((x, y, 100))
                noise_map[i, j] = 100 - signal
        return noise_map