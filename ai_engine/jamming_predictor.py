"""
Jamming Predictor - Predicts potential jamming attacks
"""

import time

import numpy as np
from typing import List, Dict


class JammingPredictor:
    """
    Predicts jamming events using pattern recognition
    """
    
    def __init__(self):
        self.prediction_history = []
        self.jamming_patterns = []
        
    def predict(self, signal_history: List[Dict]) -> Dict:
        """
        Predict jamming probability
        """
        if len(signal_history) < 10:
            return {
                'probability': 0.0,
                'confidence': 0.0,
                'status': 'insufficient_data'
            }
            
        # Extract recent signals
        recent = [s['signal'] for s in signal_history[-20:]]
        interferences = [s['interference'] for s in signal_history[-20:]]
        
        # Analyze patterns
        pattern_score = self._detect_jamming_pattern(recent, interferences)
        
        # Calculate probability
        probability = min(1.0, pattern_score * 1.2)
        
        # Determine confidence
        confidence = min(1.0, len(signal_history) / 50)
        
        result = {
            'probability': probability,
            'confidence': confidence,
            'status': 'JAMMING_DETECTED' if probability > 0.7 else 'NORMAL',
            'pattern_score': pattern_score,
            'timestamp': time.time()
        }
        
        self.prediction_history.append(result)
        return result
        
    def _detect_jamming_pattern(self, signals: List[float], interferences: List[float]) -> float:
        """
        Detect jamming patterns in signal data
        """
        # Convert to numpy arrays
        signals = np.array(signals)
        interferences = np.array(interferences)
        
        # Jamming patterns:
        # 1. Sudden signal drop
        # 2. High variance in interference
        # 3. Correlated signal drops across nodes
        
        # Calculate metrics
        if len(signals) > 5:
            drop_rate = (signals[-1] - signals[0]) / len(signals)
            variance = np.var(interferences)
            
            # Score based on patterns
            score = 0
            
            # Sudden drop
            if drop_rate < -5:
                score += 0.4
                
            # High variance
            if variance > 0.1:
                score += 0.3
                
            # Persistent low signal
            if np.mean(signals[-5:]) < 30:
                score += 0.3
                
            return min(1.0, score)
            
        return 0.0