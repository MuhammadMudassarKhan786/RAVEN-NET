"""
Test Script for RAVEN-NET AI Enhancements
Tests all Level 3 & 4 AI modules
"""

import time
import numpy as np
import random
from ai_engine import (
    DeepSignalPredictor,
    AnomalyDetector,
    RLSwarmOptimizer
)

def test_deep_predictor():
    """Test Deep Signal Predictor"""
    print("\n" + "=" * 60)
    print("🧠 Testing Deep Signal Predictor (LSTM)")
    print("=" * 60)
    
    # Generate synthetic signal
    np.random.seed(42)
    t = np.linspace(0, 10, 200)
    signal = 0.8 + 0.15 * np.sin(t) + 0.05 * np.random.randn(len(t))
    signal[100:130] *= 0.4  # Simulate jamming drop
    signal_list = signal.tolist()
    
    predictor = DeepSignalPredictor(sequence_length=20, prediction_horizon=5)
    
    # Train
    print("\n[1] Training LSTM...")
    train_result = predictor.train(signal_list[:150], epochs=20, verbose=0)
    print(f"    Status: {train_result.get('status', 'unknown')}")
    if 'accuracy' in train_result:
        print(f"    Accuracy: {train_result['accuracy']:.3f}")
    
    # Predict
    print("\n[2] Predicting Future Signal...")
    recent = signal_list[-30:]
    prediction = predictor.predict(recent)
    print(f"    Status: {prediction['status']}")
    print(f"    Trend: {prediction['trend']}")
    print(f"    Confidence: {prediction['confidence']:.3f}")
    print(f"    Predictions: {[f'{p:.3f}' for p in prediction['prediction']]}")
    
    # Jamming probability
    jam_prob = predictor.predict_jamming_probability(recent)
    print(f"\n[3] Jamming Probability: {jam_prob*100:.1f}%")
    
    # Stats
    stats = predictor.get_stats()
    print(f"\n[4] Stats:")
    for key, value in stats.items():
        print(f"    {key}: {value}")
    
    return predictor

def test_anomaly_detector():
    """Test Anomaly Detector"""
    print("\n" + "=" * 60)
    print("🔍 Testing Anomaly Detector (Isolation Forest)")
    print("=" * 60)
    
    # Generate normal data
    np.random.seed(42)
    normal_data = []
    for i in range(100):
        entry = {
            'rssi': max(0, min(1, 0.7 + 0.15 * np.random.randn())),
            'packet_loss': max(0, min(1, 0.05 + 0.03 * np.random.randn())),
            'latency': max(0, 20 + 10 * np.random.randn()),
            'snr': max(0, min(1, 0.7 + 0.15 * np.random.randn())),
            'throughput': max(0, min(1, 0.8 + 0.15 * np.random.randn())),
            'interference': max(0, min(1, 0.1 + 0.05 * np.random.randn())),
            'noise_level': max(0, min(1, 0.1 + 0.05 * np.random.randn()))
        }
        normal_data.append(entry)
    
    # Anomaly data
    anomaly_data = {
        'rssi': 0.15,
        'packet_loss': 0.85,
        'latency': 150,
        'snr': 0.12,
        'throughput': 0.05,
        'interference': 0.92,
        'noise_level': 0.88
    }
    
    detector = AnomalyDetector(contamination=0.1)
    
    # Train
    print("\n[1] Training Isolation Forest...")
    train_result = detector.train(normal_data)
    print(f"    Status: {train_result.get('status', 'unknown')}")
    
    # Test normal
    print("\n[2] Testing Normal Sample...")
    result = detector.detect(normal_data[0])
    print(f"    Is Anomaly: {result['is_anomaly']}")
    print(f"    Confidence: {result['confidence']:.3f}")
    
    # Test anomaly
    print("\n[3] Testing Anomaly Sample (Jamming)...")
    result = detector.detect(anomaly_data)
    print(f"    Is Anomaly: {result['is_anomaly']}")
    print(f"    Confidence: {result['confidence']:.3f}")
    print(f"    Score: {result['score']:.3f}")
    
    # Test jamming
    print("\n[4] Jamming Detection...")
    jam_result = detector.detect_jamming(anomaly_data)
    print(f"    Is Jamming: {jam_result['is_jamming']}")
    print(f"    Confidence: {jam_result['confidence']:.3f}")
    print(f"    Indicators: {jam_result['indicator_count']}/5")
    
    return detector

def test_rl_optimizer():
    """Test RL Swarm Optimizer"""
    print("\n" + "=" * 60)
    print("🤖 Testing RL Swarm Optimizer (DQN)")
    print("=" * 60)
    
    optimizer = RLSwarmOptimizer(state_size=12, action_size=8)
    
    # Test drone data
    test_drone = {
        'rssi': 0.35,
        'packet_loss': 0.45,
        'latency': 80.0,
        'snr': 0.30,
        'throughput': 40.0,
        'interference': 0.55,
        'battery': 65.0,
        'neighbor_count': 2,
        'distance': 350,
        'node_density': 0.4,
        'signal_trend': -0.15,
        'jam_probability': 0.72
    }
    
    print("\n[1] Getting Optimal Decision...")
    decision = optimizer.get_optimal_decision(test_drone)
    print(f"    Action: {decision['action']}")
    print(f"    Confidence: {decision['confidence']:.3f}")
    print(f"    Explanation: {decision['explanation']}")
    
    # Train
    print("\n[2] Training DQN with Sample Data...")
    for episode in range(20):
        state = np.random.rand(12)
        action = random.randint(0, 7)
        next_state = np.random.rand(12)
        reward = random.uniform(-10, 30)
        optimizer.remember(state, action, reward, next_state, done=False)
    
    result = optimizer.replay(batch_size=10)
    print(f"    Status: {result.get('status', 'unknown')}")
    if 'loss' in result:
        print(f"    Loss: {result['loss']:.4f}")
    print(f"    Epsilon: {optimizer.epsilon:.3f}")
    print(f"    Memory Size: {len(optimizer.memory)}")
    
    # Performance
    stats = optimizer.get_performance()
    print(f"\n[3] Performance:")
    for key, value in stats.items():
        print(f"    {key}: {value}")
    
    return optimizer

def main():
    """Run all tests"""
    print("=" * 60)
    print("🧠 RAVEN-NET AI Enhancements Test Suite")
    print("=" * 60)
    print("\nTesting Level 3 & 4 AI Modules:\n")
    print("  ✅ Level 3: Deep Learning (LSTM + Isolation Forest)")
    print("  ✅ Level 4: Reinforcement Learning (DQN)")
    print("\n" + "=" * 60)
    
    start_time = time.time()
    
    # Test all modules
    test_deep_predictor()
    test_anomaly_detector()
    test_rl_optimizer()
    
    elapsed = time.time() - start_time
    
    print("\n" + "=" * 60)
    print(f"✅ All Tests Completed in {elapsed:.2f} seconds!")
    print("=" * 60)

if __name__ == "__main__":
    main()