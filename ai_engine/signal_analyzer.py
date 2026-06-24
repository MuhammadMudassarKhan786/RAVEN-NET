"""
Signal Analyzer - AI-powered signal quality analysis
"""

import time

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from typing import List, Dict


class SignalAnalyzer:
    """
    Analyzes signal quality and detects patterns
    """
    
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=10, random_state=42)
        self.is_trained = False
        self.analysis_history = []
        
    def analyze(self, signal_strength: float, interference: float) -> Dict:
        """
        Analyze a single signal reading
        """
        # Calculate metrics
        quality = max(0, min(1, 1 - interference))
        
        # Classify
        if quality > 0.7:
            status = "EXCELLENT"
        elif quality > 0.5:
            status = "GOOD"
        elif quality > 0.3:
            status = "FAIR"
        else:
            status = "POOR"
            
        result = {
            'quality': quality,
            'status': status,
            'signal': signal_strength,
            'interference': interference,
            'timestamp': time.time()
        }
        
        self.analysis_history.append(result)
        return result
        
    def analyze_advanced(self, signal_history: List[Dict]) -> Dict:
        """
        Advanced analysis using multiple data points
        """
        if len(signal_history) < 5:
            return {'status': 'insufficient_data'}
            
        signals = [s['signal'] for s in signal_history[-10:]]
        interferences = [s['interference'] for s in signal_history[-10:]]
        
        # Calculate statistics
        avg_signal = np.mean(signals)
        std_signal = np.std(signals)
        avg_interference = np.mean(interferences)
        
        # Detect trends
        trend = 'stable'
        if len(signals) > 5:
            if signals[-1] < signals[0] * 0.7:
                trend = 'degrading'
            elif signals[-1] > signals[0] * 1.3:
                trend = 'improving'
                
        return {
            'avg_signal': avg_signal,
            'std_signal': std_signal,
            'avg_interference': avg_interference,
            'trend': trend,
            'status': self._classify_trend(trend, avg_signal)
        }
        
    def _classify_trend(self, trend: str, avg_signal: float) -> str:
        """Classify the overall trend"""
        if trend == 'degrading' and avg_signal < 50:
            return 'CRITICAL'
        elif trend == 'degrading':
            return 'WARNING'
        elif trend == 'improving':
            return 'IMPROVING'
        else:
            return 'STABLE'