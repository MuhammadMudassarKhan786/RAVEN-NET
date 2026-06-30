"""
RAVEN-NET AI Model Training Script
Trains all Level 3 & 4 AI models with TensorFlow
"""

import numpy as np
import time
import os
import warnings
warnings.filterwarnings('ignore')

# Import AI modules
from ai_engine import DeepSignalPredictor, AnomalyDetector, RLSwarmOptimizer

def generate_training_data():
    """Generate synthetic training data"""
    print("📊 Generating Training Data...")
    
    # Signal data with jamming patterns
    np.random.seed(42)
    t = np.linspace(0, 10, 500)
    signal = 0.8 + 0.15 * np.sin(t) + 0.05 * np.random.randn(len(t))
    signal[200:260] *= 0.3  # Jamming simulation
    signal[350:400] *= 0.5  # Interference
    signal_list = signal.tolist()
    
    # Normal communication data (for anomaly detection)
    normal_data = []
    for i in range(200):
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
    
    return signal_list, normal_data

def train_deep_predictor(signal_data):
    """Train Deep Signal Predictor (LSTM)"""
    print("\n" + "=" * 60)
    print("🧠 Training Deep Signal Predictor (LSTM Neural Network)")
    print("=" * 60)
    
    predictor = DeepSignalPredictor(sequence_length=20, prediction_horizon=5)
    
    # Check TensorFlow availability
    try:
        import tensorflow as tf
        print(f"✅ TensorFlow {tf.__version__} available")
    except:
        print("ℹ️ TensorFlow not available - using fallback")
    
    # Train
    result = predictor.train(signal_data, epochs=50, verbose=1)
    print(f"  Status: {result.get('status', 'unknown')}")
    if 'accuracy' in result:
        print(f"  Accuracy: {result['accuracy']:.3f}")
    if 'loss' in result:
        print(f"  Loss: {result['loss']:.4f}")
    
    # Test prediction
    test_signal = signal_data[-30:]
    pred = predictor.predict(test_signal)
    print(f"  Prediction Test: {[f'{x:.3f}' for x in pred['prediction']]}")
    
    if predictor.is_trained:
        print("  ✅ LSTM Model trained successfully!")
    else:
        print("  ⚠️ Using fallback predictor")
    
    return predictor

def train_anomaly_detector(normal_data):
    """Train Anomaly Detector (Isolation Forest)"""
    print("\n" + "=" * 60)
    print("🔍 Training Anomaly Detector (Isolation Forest)")
    print("=" * 60)
    
    detector = AnomalyDetector(contamination=0.1)
    
    # Check sklearn
    try:
        import sklearn
        print(f"✅ Scikit-learn {sklearn.__version__} available")
    except:
        print("ℹ️ Scikit-learn not available - using fallback")
    
    # Train
    result = detector.train(normal_data)
    print(f"  Status: {result.get('status', 'unknown')}")
    if 'samples' in result:
        print(f"  Samples: {result['samples']}")
    
    # Test anomaly detection
    test_anomaly = {
        'rssi': 0.15,
        'packet_loss': 0.85,
        'latency': 150,
        'snr': 0.12,
        'throughput': 0.05,
        'interference': 0.92,
        'noise_level': 0.88
    }
    result = detector.detect(test_anomaly)
    print(f"  Test Anomaly: {result['is_anomaly']}")
    
    if detector.is_trained:
        print("  ✅ Isolation Forest trained successfully!")
    else:
        print("  ⚠️ Using fallback detector")
    
    return detector

def train_rl_optimizer():
    """Train RL Swarm Optimizer (DQN)"""
    print("\n" + "=" * 60)
    print("🤖 Training RL Swarm Optimizer (Deep Q-Network)")
    print("=" * 60)
    
    optimizer = RLSwarmOptimizer(state_size=12, action_size=8)
    
    # Check TensorFlow
    try:
        import tensorflow as tf
        print(f"✅ TensorFlow {tf.__version__} available for DQN")
    except:
        print("ℹ️ TensorFlow not available - using Q-Table fallback")
    
    # Training episodes
    print("  Training DQN Agent...")
    for episode in range(50):
        state = np.random.rand(12)
        action = np.random.randint(0, 8)
        reward = np.random.uniform(-5, 25)
        next_state = np.random.rand(12)
        done = episode % 10 == 9
        
        optimizer.remember(state, action, reward, next_state, done)
        
        if episode % 5 == 0 and len(optimizer.memory) > 32:
            result = optimizer.replay(batch_size=32)
            if result.get('status') == 'success':
                if episode % 10 == 0:
                    print(f"    Episode {episode}: Loss={result.get('loss', 0):.4f}, Epsilon={optimizer.epsilon:.3f}")
        
        if episode % 10 == 0 and episode > 0:
            optimizer._update_target_model()
    
    print(f"  Episodes: {optimizer.training_episodes}")
    print(f"  Memory Size: {len(optimizer.memory)}")
    print(f"  Epsilon: {optimizer.epsilon:.3f}")
    
    if optimizer.model is not None:
        print("  ✅ DQN Model trained successfully!")
    else:
        print("  ⚠️ Using Q-Table fallback")
    
    return optimizer

def save_models(predictor, detector, optimizer):
    """Save trained models"""
    print("\n" + "=" * 60)
    print("💾 Saving Trained Models")
    print("=" * 60)
    
    os.makedirs('models', exist_ok=True)
    
    # Save LSTM model
    if predictor.is_trained and predictor.model is not None:
        try:
            predictor.model.save('models/lstm_model.h5')
            print("  ✅ LSTM model saved: models/lstm_model.h5")
        except Exception as e:
            print(f"  ⚠️ Could not save LSTM model: {e}")
    
    # Save Isolation Forest
    if detector.is_trained and detector.model is not None:
        try:
            import pickle
            with open('models/isolation_forest.pkl', 'wb') as f:
                pickle.dump(detector.model, f)
            print("  ✅ Isolation Forest saved: models/isolation_forest.pkl")
        except Exception as e:
            print(f"  ⚠️ Could not save Isolation Forest: {e}")
    
    # Save DQN weights
    if optimizer.model is not None:
        try:
            optimizer.model.save('models/dqn_weights.h5')
            print("  ✅ DQN weights saved: models/dqn_weights.h5")
        except Exception as e:
            print(f"  ⚠️ Could not save DQN weights: {e}")
    
    print("\n  📁 Models saved in 'models/' directory")

def main():
    """Main training pipeline"""
    print("=" * 60)
    print("🚀 RAVEN-NET AI Model Training Pipeline")
    print("=" * 60)
    print("\nTraining Level 3 & 4 AI Models with TensorFlow:\n")
    
    start_time = time.time()
    
    # Generate data
    signal_data, normal_data = generate_training_data()
    print(f"✅ Generated {len(signal_data)} signal samples")
    print(f"✅ Generated {len(normal_data)} normal data samples")
    
    # Train all models
    predictor = train_deep_predictor(signal_data)
    detector = train_anomaly_detector(normal_data)
    optimizer = train_rl_optimizer()
    
    # Save models
    save_models(predictor, detector, optimizer)
    
    elapsed = time.time() - start_time
    
    print("\n" + "=" * 60)
    print(f"✅ All Models Trained in {elapsed:.2f} seconds!")
    print("=" * 60)
    
    print("\n📋 Training Summary:")
    print("  ✅ Deep Signal Predictor (LSTM) -", "Trained" if predictor.is_trained else "Fallback")
    print("  ✅ Anomaly Detector (Isolation Forest) -", "Trained" if detector.is_trained else "Fallback")
    print("  ✅ RL Swarm Optimizer (DQN) -", "Trained" if optimizer.model is not None else "Fallback")
    
    print("\n🚀 Ready for inference!")
    print("\n💡 Run: python test_ai_enhancements.py")
    print("💡 Run: python interactive_simulation.py")

if __name__ == "__main__":
    main()