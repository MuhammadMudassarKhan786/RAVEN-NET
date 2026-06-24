"""
Signal Processing Utilities
RAVEN-NET Signal Analysis and Processing
"""

import numpy as np
from typing import List, Tuple, Dict, Optional
import math
import time

# Try importing scipy, but provide fallbacks if not available
try:
    from scipy import signal
    from scipy.fft import fft, fftfreq
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False
    # Define fallback functions
    def fft(x):
        return np.fft.fft(x)
    def fftfreq(n, d=1.0):
        return np.fft.fftfreq(n, d)


class SignalUtils:
    """
    Comprehensive signal processing utilities
    """
    
    @staticmethod
    def moving_average(data: List[float], window: int = 5) -> List[float]:
        """
        Calculate moving average of signal
        
        Args:
            data: List of signal values
            window: Size of moving window
            
        Returns:
            Smoothed signal
        """
        if not data:
            return []
            
        if len(data) < window:
            return data[:]
            
        result = []
        for i in range(len(data) - window + 1):
            avg = np.mean(data[i:i+window])
            result.append(avg)
        return result
        
    @staticmethod
    def exponential_smoothing(data: List[float], alpha: float = 0.3) -> List[float]:
        """
        Apply exponential smoothing to signal
        
        Args:
            data: List of signal values
            alpha: Smoothing factor (0-1)
            
        Returns:
            Smoothed signal
        """
        if not data:
            return []
            
        result = [data[0]]
        for i in range(1, len(data)):
            result.append(alpha * data[i] + (1 - alpha) * result[-1])
        return result
        
    @staticmethod
    def calculate_snr(signal_power: float, noise_power: float) -> float:
        """
        Calculate Signal-to-Noise Ratio in dB
        
        Args:
            signal_power: Signal power
            noise_power: Noise power
            
        Returns:
            SNR in dB
        """
        if noise_power == 0:
            return float('inf')
        if signal_power < 0:
            signal_power = abs(signal_power)
        return 10 * np.log10(signal_power / noise_power)
        
    @staticmethod
    def normalize_signal(signal: float, min_val: float = -100, max_val: float = 0) -> float:
        """
        Normalize signal to 0-1 range
        
        Args:
            signal: Raw signal value
            min_val: Minimum expected value
            max_val: Maximum expected value
            
        Returns:
            Normalized signal (0-1)
        """
        if max_val == min_val:
            return 0.5
        normalized = (signal - min_val) / (max_val - min_val)
        return max(0, min(1, normalized))
        
    @staticmethod
    def detect_drop(signal_history: List[float], threshold: float = 0.3) -> Dict:
        """
        Detect sudden signal drop
        
        Args:
            signal_history: List of historical signal values
            threshold: Drop threshold (0-1)
            
        Returns:
            Dictionary with detection results
        """
        if len(signal_history) < 5:
            return {'detected': False, 'reason': 'insufficient_data', 'drop_percentage': 0}
            
        recent = signal_history[-5:]
        previous = signal_history[-10:-5] if len(signal_history) >= 10 else []
        
        if not previous:
            return {'detected': False, 'reason': 'no_previous_data', 'drop_percentage': 0}
            
        avg_recent = np.mean(recent)
        avg_previous = np.mean(previous)
        
        if avg_previous == 0:
            return {'detected': False, 'reason': 'zero_baseline', 'drop_percentage': 0}
            
        drop_percentage = 1 - (avg_recent / avg_previous)
        detected = drop_percentage > threshold
        
        return {
            'detected': detected,
            'drop_percentage': float(drop_percentage),
            'threshold': threshold,
            'avg_recent': float(avg_recent),
            'avg_previous': float(avg_previous),
            'reason': 'drop_detected' if detected else 'normal'
        }
        
    @staticmethod
    def calculate_stability(signal_history: List[float]) -> float:
        """
        Calculate signal stability (0-1)
        
        Args:
            signal_history: List of historical signal values
            
        Returns:
            Stability score (0-1)
        """
        if len(signal_history) < 10:
            return 0.5
            
        recent = signal_history[-10:]
        std_dev = np.std(recent)
        mean = np.mean(recent)
        
        if mean == 0:
            return 0.5
            
        # Normalized stability (lower std_dev = higher stability)
        stability = 1 - min(1, std_dev / mean)
        return max(0, min(1, stability))
        
    @staticmethod
    def classify_signal_quality(signal: float) -> str:
        """
        Classify signal quality
        
        Args:
            signal: Signal value
            
        Returns:
            Quality classification string
        """
        if signal > 70:
            return "EXCELLENT"
        elif signal > 50:
            return "GOOD"
        elif signal > 30:
            return "FAIR"
        elif signal > 15:
            return "POOR"
        else:
            return "CRITICAL"
            
    @staticmethod
    def calculate_rssi_distance(rssi: float, tx_power: float, frequency: float = 2.4) -> float:
        """
        Calculate distance from RSSI using Free Space Path Loss
        
        Args:
            rssi: Received Signal Strength Indicator (dBm)
            tx_power: Transmission power (dBm)
            frequency: Frequency in GHz
            
        Returns:
            Distance in meters
        """
        if rssi >= tx_power:
            return 0
            
        path_loss = tx_power - rssi
        # FSPL = 20*log10(d) + 20*log10(f) + 32.44
        # d = 10^((FSPL - 20*log10(f) - 32.44)/20)
        distance = 10 ** ((path_loss - 20 * np.log10(frequency) - 32.44) / 20)
        return max(0, distance)
        
    @staticmethod
    def calculate_path_loss(distance: float, frequency: float = 2.4) -> float:
        """
        Calculate Free Space Path Loss
        
        Args:
            distance: Distance in meters
            frequency: Frequency in GHz
            
        Returns:
            Path loss in dB
        """
        if distance <= 0:
            return 0
        return 20 * np.log10(distance) + 20 * np.log10(frequency) + 32.44
        
    @staticmethod
    def detect_interference_pattern(signal_history: List[float], window: int = 10) -> Dict:
        """
        Detect interference patterns in signal
        
        Args:
            signal_history: List of historical signal values
            window: Analysis window size
            
        Returns:
            Dictionary with pattern detection results
        """
        if len(signal_history) < window:
            return {'pattern': 'insufficient_data', 'confidence': 0, 'mean': 0, 'std': 0}
            
        recent = signal_history[-window:]
        
        # Calculate features
        mean = np.mean(recent)
        std = np.std(recent)
        variance = np.var(recent)
        
        # Detect patterns
        if std > 20 and variance > 400:
            pattern = 'high_variance_interference'
            confidence = min(1, std / 30)
        elif std > 10:
            pattern = 'moderate_interference'
            confidence = min(1, std / 20)
        elif mean < 30:
            pattern = 'signal_attenuation'
            confidence = 1 - mean / 30
        else:
            pattern = 'stable'
            confidence = max(0, 1 - std / 10)
            
        return {
            'pattern': pattern,
            'confidence': float(max(0, min(1, confidence))),
            'mean': float(mean),
            'std': float(std),
            'variance': float(variance)
        }
        
    @staticmethod
    def filter_noise(signal_data: List[float], method: str = 'median', window: int = 3) -> List[float]:
        """
        Apply noise filtering to signal
        
        Args:
            signal_data: List of signal values
            method: Filtering method ('median', 'moving_average', 'exponential')
            window: Filter window size
            
        Returns:
            Filtered signal
        """
        if not signal_data:
            return []
            
        if len(signal_data) < window:
            return signal_data[:]
            
        if method == 'median':
            # Manual median filter
            filtered = []
            half = window // 2
            for i in range(len(signal_data)):
                start = max(0, i - half)
                end = min(len(signal_data), i + half + 1)
                window_data = signal_data[start:end]
                filtered.append(float(np.median(window_data)))
            return filtered
            
        elif method == 'moving_average':
            return SignalUtils.moving_average(signal_data, window)
            
        elif method == 'exponential':
            return SignalUtils.exponential_smoothing(signal_data, 0.3)
            
        else:
            return signal_data[:]
            
    @staticmethod
    def compute_spectral_analysis(signal_data: List[float], sampling_rate: float = 100) -> Dict:
        """
        Compute spectral analysis of signal
        
        Args:
            signal_data: List of signal values
            sampling_rate: Sampling rate in Hz
            
        Returns:
            Dictionary with spectral analysis results
        """
        if len(signal_data) < 10:
            return {'status': 'insufficient_data', 'dominant_frequency': 0}
            
        # Compute FFT
        n = len(signal_data)
        fft_data = np.fft.fft(signal_data)
        freqs = np.fft.fftfreq(n, 1/sampling_rate)
        
        # Get magnitude spectrum (positive frequencies only)
        magnitude = np.abs(fft_data[:n//2])
        frequencies = freqs[:n//2]
        
        # Find dominant frequencies
        if len(magnitude) > 0 and np.max(magnitude) > 0:
            dominant_idx = np.argmax(magnitude)
            dominant_freq = frequencies[dominant_idx]
            dominant_magnitude = magnitude[dominant_idx]
        else:
            dominant_freq = 0
            dominant_magnitude = 0
            
        # Calculate total power
        total_power = float(np.sum(magnitude**2))
        
        # Get top 5 frequency components
        if len(magnitude) > 0:
            top_indices = np.argsort(magnitude)[-5:][::-1]
            components = [(float(frequencies[i]), float(magnitude[i])) for i in top_indices if magnitude[i] > 0]
        else:
            components = []
            
        return {
            'status': 'success',
            'dominant_frequency': float(dominant_freq),
            'dominant_magnitude': float(dominant_magnitude),
            'total_power': total_power,
            'mean_power': float(np.mean(magnitude**2)) if len(magnitude) > 0 else 0,
            'frequency_components': components
        }
        
    @staticmethod
    def correlate_signals(signal1: List[float], signal2: List[float]) -> Dict:
        """
        Compute correlation between two signals
        
        Args:
            signal1: First signal
            signal2: Second signal
            
        Returns:
            Dictionary with correlation results
        """
        if len(signal1) != len(signal2):
            return {'status': 'invalid_data', 'correlation': 0}
            
        if len(signal1) < 5:
            return {'status': 'insufficient_data', 'correlation': 0}
            
        correlation = np.corrcoef(signal1, signal2)[0, 1]
        
        # Handle NaN
        if np.isnan(correlation):
            correlation = 0
            
        abs_corr = abs(correlation)
        if abs_corr > 0.7:
            strength = 'strong'
        elif abs_corr > 0.3:
            strength = 'moderate'
        else:
            strength = 'weak'
            
        return {
            'status': 'success',
            'correlation': float(correlation),
            'strength': strength,
            'direction': 'positive' if correlation > 0 else 'negative'
        }
        
    @staticmethod
    def generate_synthetic_signal(length: int, pattern: str = 'sinusoidal', noise_level: float = 0.1) -> List[float]:
        """
        Generate synthetic signal for testing
        
        Args:
            length: Number of samples
            pattern: Signal pattern ('sinusoidal', 'step', 'random')
            noise_level: Noise amplitude (0-1)
            
        Returns:
            Generated signal
        """
        t = np.linspace(0, 10, length)
        
        if pattern == 'sinusoidal':
            signal = np.sin(2 * np.pi * 1 * t)
        elif pattern == 'step':
            signal = np.where(t > 5, 1, 0)
        elif pattern == 'sawtooth':
            signal = 2 * (t / 10 - np.floor(t / 10 + 0.5))
        elif pattern == 'random':
            signal = np.random.normal(0, 1, length)
        else:
            signal = np.sin(2 * np.pi * 1 * t)
            
        # Add noise
        noise = np.random.normal(0, noise_level, length)
        signal = signal + noise
        
        # Normalize to 0-100 range
        signal = (signal - np.min(signal)) / (np.max(signal) - np.min(signal) + 0.001) * 100
        
        return signal.tolist()
        
    @staticmethod
    def calculate_quality_metrics(signal_history: List[float]) -> Dict:
        """
        Calculate comprehensive quality metrics
        
        Args:
            signal_history: List of historical signal values
            
        Returns:
            Dictionary with quality metrics
        """
        if not signal_history:
            return {'status': 'no_data', 'quality': 'UNKNOWN'}
            
        recent = signal_history[-20:] if len(signal_history) > 20 else signal_history
        
        mean_val = np.mean(recent)
        std_val = np.std(recent)
        
        metrics = {
            'status': 'success',
            'mean': float(mean_val),
            'std': float(std_val),
            'min': float(np.min(recent)),
            'max': float(np.max(recent)),
            'range': float(np.max(recent) - np.min(recent)),
            'stability': SignalUtils.calculate_stability(recent),
            'quality': SignalUtils.classify_signal_quality(mean_val),
            'sample_count': len(recent)
        }
        
        # Detect drops
        drop_detection = SignalUtils.detect_drop(signal_history)
        metrics['drop_detected'] = drop_detection.get('detected', False)
        metrics['drop_percentage'] = drop_detection.get('drop_percentage', 0)
        
        # Detect interference patterns
        pattern = SignalUtils.detect_interference_pattern(signal_history)
        metrics['interference_pattern'] = pattern.get('pattern', 'unknown')
        metrics['interference_confidence'] = pattern.get('confidence', 0)
        
        return metrics
        
    @staticmethod
    def smooth_signal(data: List[float], method: str = 'moving_average', window: int = 5) -> List[float]:
        """
        Smooth signal using various methods
        
        Args:
            data: List of signal values
            method: Smoothing method ('moving_average', 'exponential', 'median')
            window: Window size
            
        Returns:
            Smoothed signal
        """
        if not data:
            return []
            
        if len(data) < window:
            return data[:]
            
        if method == 'moving_average':
            return SignalUtils.moving_average(data, window)
        elif method == 'exponential':
            return SignalUtils.exponential_smoothing(data, 0.3)
        elif method == 'median':
            return SignalUtils.filter_noise(data, 'median', window)
        else:
            return data[:]
            
    @staticmethod
    def detect_anomalies(signal_data: List[float], threshold: float = 2.0) -> Dict:
        """
        Detect anomalies in signal data
        
        Args:
            signal_data: List of signal values
            threshold: Z-score threshold for anomaly detection
            
        Returns:
            Dictionary with anomaly detection results
        """
        if len(signal_data) < 10:
            return {'anomalies': [], 'count': 0, 'status': 'insufficient_data'}
            
        mean = np.mean(signal_data)
        std = np.std(signal_data)
        
        anomalies = []
        for i, value in enumerate(signal_data):
            z_score = (value - mean) / std if std > 0 else 0
            if abs(z_score) > threshold:
                anomalies.append({
                    'index': i,
                    'value': float(value),
                    'z_score': float(z_score)
                })
                
        return {
            'status': 'success',
            'anomalies': anomalies,
            'count': len(anomalies),
            'threshold': threshold,
            'mean': float(mean),
            'std': float(std)
        }


# === DEMONSTRATION ===
def demonstrate_signal_utils():
    """
    Demonstrate signal utilities functionality
    """
    print("=" * 60)
    print("RAVEN-NET Signal Utilities Demonstration")
    print("=" * 60)
    
    # Generate test signal
    signal_data = SignalUtils.generate_synthetic_signal(50, 'sinusoidal', 0.15)
    
    print("\n[1] Signal Generation")
    print("-" * 40)
    print(f"  Generated {len(signal_data)} samples")
    print(f"  Min: {min(signal_data):.2f}")
    print(f"  Max: {max(signal_data):.2f}")
    print(f"  Mean: {np.mean(signal_data):.2f}")
    
    print("\n[2] Signal Smoothing")
    print("-" * 40)
    
    smoothed = SignalUtils.moving_average(signal_data, 5)
    print(f"  Moving average applied (window=5)")
    print(f"  Original length: {len(signal_data)}")
    print(f"  Smoothed length: {len(smoothed)}")
    
    print("\n[3] Signal Quality Classification")
    print("-" * 40)
    
    test_values = [80, 60, 40, 20, 5]
    for val in test_values:
        quality = SignalUtils.classify_signal_quality(val)
        print(f"  Signal {val}: {quality}")
        
    print("\n[4] Drop Detection")
    print("-" * 40)
    
    test_signal = [80, 75, 70, 65, 20, 18, 15, 80, 85]
    drop_result = SignalUtils.detect_drop(test_signal)
    print(f"  Drop detected: {drop_result['detected']}")
    print(f"  Drop percentage: {drop_result['drop_percentage']:.2%}")
    
    print("\n[5] Interference Pattern Detection")
    print("-" * 40)
    
    pattern_result = SignalUtils.detect_interference_pattern(test_signal)
    print(f"  Pattern: {pattern_result['pattern']}")
    print(f"  Confidence: {pattern_result['confidence']:.2f}")
    
    print("\n[6] Quality Metrics")
    print("-" * 40)
    
    quality_metrics = SignalUtils.calculate_quality_metrics(test_signal)
    print(f"  Mean: {quality_metrics['mean']:.2f}")
    print(f"  Std: {quality_metrics['std']:.2f}")
    print(f"  Stability: {quality_metrics['stability']:.2f}")
    print(f"  Quality: {quality_metrics['quality']}")
    
    print("\n[7] SNR Calculation")
    print("-" * 40)
    
    snr = SignalUtils.calculate_snr(100, 10)
    print(f"  SNR (100 signal, 10 noise): {snr:.2f} dB")
    
    print("\n✅ Signal Utilities Demonstration Complete!")


if __name__ == "__main__":
    demonstrate_signal_utils()