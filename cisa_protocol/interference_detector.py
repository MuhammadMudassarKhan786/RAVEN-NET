"""
Interference Detector - Detects interference levels from signal data
"""

import numpy as np
from typing import Dict, List


class InterferenceDetector:
    """
    Detects and classifies interference levels
    """
    
    def __init__(self):
        self.history = []
        self.threshold_low = 0.3
        self.threshold_medium = 0.5
        self.threshold_high = 0.7
        
    def detect(self, signal_strength: float) -> float:
        """
        Detect interference level from signal strength
        Returns value between 0 and 1
        """
        # Normalize signal strength (assume -100 to 0 dBm)
        normalized = max(0, min(1, (-signal_strength) / 100))
        
        # Add some noise for realism
        noise = np.random.normal(0, 0.05)
        interference = max(0, min(1, normalized + noise))
        
        self.history.append(interference)
        if len(self.history) > 100:
            self.history = self.history[-100:]
            
        return interference
        
    def classify(self, interference: float) -> str:
        """
        Classify interference level
        """
        if interference > self.threshold_high:
            return "HIGH"
        elif interference > self.threshold_medium:
            return "MEDIUM"
        elif interference > self.threshold_low:
            return "LOW"
        else:
            return "NONE"
            
    def detect_jamming(self, signal_history: List[float]) -> Dict:
        """
        Detect potential jamming patterns
        """
        if len(signal_history) < 10:
            return {'is_jamming': False, 'confidence': 0}
            
        recent = signal_history[-10:]
        avg = np.mean(recent)
        std = np.std(recent)
        
        # Jamming characterized by sudden drop and high variance
        if avg < 20 and std > 15:
            return {'is_jamming': True, 'confidence': min(1, std/20)}
            
        return {'is_jamming': False, 'confidence': 0}