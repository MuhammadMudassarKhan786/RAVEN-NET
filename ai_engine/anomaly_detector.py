"""
Anomaly Detector - Isolation Forest for Anomaly Detection
RAVEN-NET Advanced AI Module - Level 3 Enhancement
"""

import numpy as np
import time
from typing import List, Dict, Tuple
from collections import deque
import warnings
warnings.filterwarnings('ignore')

# Try to import sklearn, fallback to simple anomaly detection
try:
    from sklearn.ensemble import IsolationForest
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("⚠️ scikit-learn not installed. Using fallback anomaly detector.")
    print("📦 Install with: pip install scikit-learn")


class AnomalyDetector:
    """
    Isolation Forest for Communication Anomaly Detection
    Detects jamming, interference, and unusual patterns
    """
    
    def __init__(self, contamination: float = 0.1):
        self.contamination = contamination
        self.model = None
        self.is_trained = False
        self.anomaly_history = deque(maxlen=100)
        self.threshold = -0.2  # Decision threshold
        
        # Feature names for explainability
        self.feature_names = [
            'rssi', 'packet_loss', 'latency', 'snr', 
            'throughput', 'interference', 'noise_level'
        ]
        
        # Fallback data
        self.baseline_stats = {}
        self.anomaly_count = 0
        
        if SKLEARN_AVAILABLE:
            self.model = IsolationForest(
                contamination=contamination,
                random_state=42,
                n_estimators=100
            )
        else:
            self.model = None
            print("ℹ️ Using fallback anomaly detector (scikit-learn not available)")
    
    def train(self, data: List[Dict]) -> Dict:
        """
        Train the isolation forest on normal data
        """
        if len(data) < 20:
            return {
                'status': 'insufficient_data',
                'message': 'Need at least 20 samples for training'
            }
        
        # Convert to feature matrix
        X = self._extract_features(data)
        
        if X.shape[0] < 10:
            return {'status': 'error', 'message': 'Not enough valid data points'}
        
        # Train with sklearn if available
        if SKLEARN_AVAILABLE and self.model is not None:
            try:
                self.model.fit(X)
                self.is_trained = True
                
                # Store baseline stats for fallback
                self.baseline_stats = {
                    'mean': np.mean(X, axis=0),
                    'std': np.std(X, axis=0),
                    'min': np.min(X, axis=0),
                    'max': np.max(X, axis=0)
                }
                
                return {
                    'status': 'success',
                    'samples': X.shape[0],
                    'features': X.shape[1],
                    'contamination': self.contamination
                }
                
            except Exception as e:
                return {
                    'status': 'error',
                    'message': str(e),
                    'fallback': self._fallback_train(X)
                }
        
        # Fallback training
        return self._fallback_train(X)
    
    def _fallback_train(self, X: np.ndarray) -> Dict:
        """
        Fallback training without sklearn
        """
        if X.shape[0] < 10:
            return {'status': 'insufficient_data'}
        
        # Store statistics for rule-based detection
        self.baseline_stats = {
            'mean': np.mean(X, axis=0),
            'std': np.std(X, axis=0) + 0.001,  # Avoid division by zero
            'min': np.min(X, axis=0),
            'max': np.max(X, axis=0)
        }
        
        self.is_trained = True
        
        return {
            'status': 'fallback',
            'message': 'Using statistical anomaly detection (no scikit-learn)',
            'samples': X.shape[0]
        }
    
    def _extract_features(self, data: List[Dict]) -> np.ndarray:
        """
        Extract feature matrix from data
        """
        features = []
        for entry in data:
            row = [
                entry.get('rssi', 0.5),
                entry.get('packet_loss', 0.0),
                entry.get('latency', 50.0) / 100.0,
                entry.get('snr', 0.5),
                entry.get('throughput', 50.0) / 100.0,
                entry.get('interference', 0.0),
                entry.get('noise_level', 0.0)
            ]
            features.append(row)
        
        return np.array(features)
    
    def detect(self, data_point: Dict) -> Dict:
        """
        Detect if a data point is anomalous
        """
        if not self.is_trained:
            return {
                'is_anomaly': False,
                'confidence': 0.0,
                'score': 0.0,
                'status': 'not_trained'
            }
        
        # Use sklearn if available
        if SKLEARN_AVAILABLE and self.model is not None:
            try:
                X = self._extract_features([data_point])
                if X.shape[0] == 0:
                    return self._fallback_detect(data_point)
                
                prediction = self.model.predict(X)[0]
                score = self.model.score_samples(X)[0]
                
                is_anomaly = prediction == -1
                confidence = min(1.0, abs(score) / 2.0)
                
                result = {
                    'is_anomaly': bool(is_anomaly),
                    'confidence': float(confidence),
                    'score': float(score),
                    'threshold': self.threshold,
                    'status': 'success'
                }
                
                if is_anomaly:
                    self.anomaly_count += 1
                    
                self.anomaly_history.append(result)
                return result
                
            except Exception as e:
                return self._fallback_detect(data_point)
        
        # Fallback detection
        return self._fallback_detect(data_point)
    
    def _fallback_detect(self, data_point: Dict) -> Dict:
        """
        Fallback anomaly detection without sklearn
        """
        if not self.baseline_stats:
            return {
                'is_anomaly': False,
                'confidence': 0.0,
                'score': 0.0,
                'status': 'no_baseline'
            }
        
        # Extract values
        values = [
            data_point.get('rssi', 0.5),
            data_point.get('packet_loss', 0.0),
            data_point.get('latency', 50.0) / 100.0,
            data_point.get('snr', 0.5),
            data_point.get('throughput', 50.0) / 100.0,
            data_point.get('interference', 0.0),
            data_point.get('noise_level', 0.0)
        ]
        
        # Calculate z-score
        z_scores = []
        for i, val in enumerate(values):
            mean = self.baseline_stats['mean'][i]
            std = self.baseline_stats['std'][i]
            z_score = abs(val - mean) / std if std > 0 else 0
            z_scores.append(z_score)
        
        # If any z-score > 3, it's an anomaly
        max_z = max(z_scores) if z_scores else 0
        is_anomaly = max_z > 3.0
        
        result = {
            'is_anomaly': bool(is_anomaly),
            'confidence': min(1.0, max_z / 5.0),
            'score': float(max_z),
            'z_scores': z_scores,
            'status': 'fallback'
        }
        
        if is_anomaly:
            self.anomaly_count += 1
        
        self.anomaly_history.append(result)
        return result
    
    def detect_jamming(self, data_point: Dict) -> Dict:
        """
        Specialized jamming detection
        """
        # First check if it's an anomaly
        anomaly_result = self.detect(data_point)
        
        # Additional jamming-specific checks
        rssi = data_point.get('rssi', 0.5)
        packet_loss = data_point.get('packet_loss', 0.0)
        interference = data_point.get('interference', 0.0)
        snr = data_point.get('snr', 0.5)
        
        # Jamming indicators
        indicators = {
            'low_rssi': rssi < 0.3,
            'high_packet_loss': packet_loss > 0.5,
            'high_interference': interference > 0.6,
            'low_snr': snr < 0.3,
            'sudden_drop': False
        }
        
        # Check for sudden drop (if history available)
        if len(self.anomaly_history) > 5:
            recent_scores = [h.get('score', 0) for h in list(self.anomaly_history)[-5:]]
            if recent_scores and recent_scores[-1] > recent_scores[0] * 2:
                indicators['sudden_drop'] = True
        
        # Count indicators
        indicator_count = sum(1 for v in indicators.values() if v)
        
        # Determine if jamming is likely
        is_jamming = indicator_count >= 3 and anomaly_result['is_anomaly']
        confidence = min(1.0, indicator_count / 5.0)
        
        return {
            'is_jamming': bool(is_jamming),
            'confidence': float(confidence),
            'indicators': indicators,
            'indicator_count': indicator_count,
            'anomaly_result': anomaly_result,
            'status': 'success'
        }
    
    def get_stats(self) -> Dict:
        """
        Get anomaly detector statistics
        """
        return {
            'is_trained': self.is_trained,
            'sklearn_available': SKLEARN_AVAILABLE,
            'anomaly_count': self.anomaly_count,
            'detection_count': len(self.anomaly_history),
            'threshold': self.threshold,
            'contamination': self.contamination
        }


# === DEMONSTRATION ===
def demonstrate_anomaly_detector():
    """
    Demonstrate the Anomaly Detector
    """
    print("=" * 60)
    print("🔍 RAVEN-NET Anomaly Detector Demo")
    print("=" * 60)
    
    # Generate normal data
    np.random.seed(42)
    normal_data = []
    for i in range(100):
        entry = {
            'rssi': 0.7 + 0.15 * np.random.randn(),
            'packet_loss': 0.05 + 0.03 * np.random.randn(),
            'latency': 20 + 10 * np.random.randn(),
            'snr': 0.7 + 0.15 * np.random.randn(),
            'throughput': 80 + 15 * np.random.randn(),
            'interference': 0.1 + 0.05 * np.random.randn(),
            'noise_level': 0.1 + 0.05 * np.random.randn()
        }
        # Clamp values
        for k in ['rssi', 'snr', 'throughput']:
            entry[k] = max(0, min(1, entry[k]))
        for k in ['packet_loss', 'interference', 'noise_level']:
            entry[k] = max(0, min(1, entry[k]))
        normal_data.append(entry)
    
    # Create anomaly data (jamming scenario)
    anomaly_data = {
        'rssi': 0.15,
        'packet_loss': 0.85,
        'latency': 150,
        'snr': 0.12,
        'throughput': 0.05,
        'interference': 0.92,
        'noise_level': 0.88
    }
    
    print(f"\n[1] Generated {len(normal_data)} normal samples")
    print(f"    Created 1 anomaly sample")
    
    # Create detector
    detector = AnomalyDetector(contamination=0.1)
    
    print(f"\n[2] Detector Configuration:")
    print(f"    Contamination: {detector.contamination}")
    print(f"    Scikit-learn Available: {SKLEARN_AVAILABLE}")
    
    # Train
    print("\n[3] Training Detector...")
    train_result = detector.train(normal_data)
    print(f"    Status: {train_result.get('status', 'unknown')}")
    
    # Test normal data
    print("\n[4] Testing Normal Sample...")
    normal_sample = normal_data[0]
    result = detector.detect(normal_sample)
    print(f"    Is Anomaly: {result['is_anomaly']}")
    print(f"    Confidence: {result['confidence']:.3f}")
    
    # Test anomaly data
    print("\n[5] Testing Anomaly Sample (Jamming)...")
    result = detector.detect(anomaly_data)
    print(f"    Is Anomaly: {result['is_anomaly']}")
    print(f"    Confidence: {result['confidence']:.3f}")
    print(f"    Score: {result['score']:.3f}")
    
    # Test jamming detection
    print("\n[6] Jamming Detection...")
    jam_result = detector.detect_jamming(anomaly_data)
    print(f"    Is Jamming: {jam_result['is_jamming']}")
    print(f"    Confidence: {jam_result['confidence']:.3f}")
    print(f"    Indicators: {jam_result['indicator_count']}/5")
    print(f"    Status: {jam_result['status']}")
    
    # Stats
    print("\n[7] Detector Statistics:")
    stats = detector.get_stats()
    for key, value in stats.items():
        print(f"    {key}: {value}")
    
    print("\n✅ Anomaly Detector Demonstration Complete!")


if __name__ == "__main__":
    demonstrate_anomaly_detector()