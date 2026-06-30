"""
Deep Signal Predictor - LSTM Neural Network for Signal Prediction
RAVEN-NET Advanced AI Module - Level 3 Enhancement
"""

# pyright: reportMissingModuleSource=false
# pyright: reportMissingImports=false
# pyright: reportAttributeAccessIssue=false
# pyright: reportArgumentType=false

import numpy as np
import time
from typing import List, Dict, Tuple
from collections import deque
import warnings
warnings.filterwarnings('ignore')

# ===== FIXED TENSORFLOW IMPORT =====
try:
    import tensorflow as tf
    import keras
    from keras import layers, models
    TF_AVAILABLE = True
    print(f"✅ TensorFlow {tf.__version__} loaded successfully")
except ImportError as e:
    TF_AVAILABLE = False
    print("⚠️ TensorFlow not installed. Using fallback predictor.")
    print(f"   Error: {e}")
    print("📦 Install with: pip install tensorflow")

class DeepSignalPredictor:
    """
    LSTM Neural Network for Signal Quality Prediction
    Predicts signal quality 5-10 steps ahead
    """
    
    def __init__(self, sequence_length: int = 20, prediction_horizon: int = 5):
        self.sequence_length = sequence_length
        self.prediction_horizon = prediction_horizon
        self.model = None
        self.is_trained = False
        self.prediction_history = deque(maxlen=100)
        self.accuracy_history = deque(maxlen=50)
        self.training_data = []
        self.labels = []
        
        # For fallback (if TensorFlow not available)
        self.fallback_predictions = deque(maxlen=20)
        
        # Build model if TensorFlow available
        if TF_AVAILABLE:
            try:
                self.model = self._build_model()
                print("✅ LSTM model built successfully")
            except Exception as e:
                self.model = None
                print(f"⚠️ Could not build LSTM model: {e}")
                print("ℹ️ Using fallback predictor")
        else:
            self.model = None
            print("ℹ️ Using fallback signal predictor (TensorFlow not available)")
        
    def _build_model(self):
        """Build LSTM neural network model"""
        if not TF_AVAILABLE:
            return None
        
        try:
            model = models.Sequential([
                # First LSTM layer with return sequences
                layers.LSTM(64, return_sequences=True, input_shape=(self.sequence_length, 1)),
                layers.Dropout(0.2),
                
                # Second LSTM layer
                layers.LSTM(32, return_sequences=True),
                layers.Dropout(0.2),
                
                # Third LSTM layer
                layers.LSTM(16),
                layers.Dropout(0.2),
                
                # Dense layers for prediction
                layers.Dense(32, activation='relu'),
                layers.Dropout(0.1),
                layers.Dense(16, activation='relu'),
                layers.Dense(self.prediction_horizon, activation='sigmoid')
            ])
            
            model.compile(
                optimizer=keras.optimizers.Adam(learning_rate=0.001),  # type: ignore
                loss='mse',
                metrics=['mae']
            )
            
            return model
        except Exception as e:
            print(f"⚠️ Error building model: {e}")
            return None
    
    def prepare_sequences(self, data: List[float]) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare sequences for LSTM training
        """
        if len(data) < self.sequence_length + self.prediction_horizon:
            return np.array([]), np.array([])
        
        X, y = [], []
        for i in range(len(data) - self.sequence_length - self.prediction_horizon + 1):
            X.append(data[i:i + self.sequence_length])
            y.append(data[i + self.sequence_length:i + self.sequence_length + self.prediction_horizon])
        
        return np.array(X), np.array(y)
    
    def train(self, signal_data: List[float], epochs: int = 50, verbose: int = 0) -> Dict:
        """
        Train the neural network on historical signal data
        """
        if not TF_AVAILABLE or self.model is None:
            return self._fallback_train(signal_data)
        
        if len(signal_data) < self.sequence_length + self.prediction_horizon + 10:
            return {
                'status': 'insufficient_data',
                'message': f'Need at least {self.sequence_length + self.prediction_horizon + 10} samples'
            }
        
        # Prepare data
        X, y = self.prepare_sequences(signal_data)
        
        if len(X) == 0 or len(y) == 0:
            return {'status': 'error', 'message': 'Failed to prepare sequences'}
        
        # Split into train/validation
        split_idx = int(len(X) * 0.8)
        X_train, X_val = X[:split_idx], X[split_idx:]
        y_train, y_val = y[:split_idx], y[split_idx:]
        
        # Reshape for LSTM
        X_train = X_train.reshape(-1, self.sequence_length, 1)
        X_val = X_val.reshape(-1, self.sequence_length, 1)
        
        # Store training data for future use
        self.training_data = signal_data[-100:]
        
        # Train
        try:
            history = self.model.fit(
                X_train, y_train,
                epochs=epochs,
                batch_size=32,
                validation_data=(X_val, y_val),
                verbose=verbose  # type: ignore
            )
            
            self.is_trained = True
            loss = history.history['loss'][-1] if history.history['loss'] else 0
            val_loss = history.history['val_loss'][-1] if history.history.get('val_loss') else 0
            
            # Store accuracy
            accuracy = 1 - min(loss, 0.5)
            self.accuracy_history.append(accuracy)
            
            return {
                'status': 'success',
                'epochs': epochs,
                'loss': loss,
                'val_loss': val_loss,
                'accuracy': accuracy,
                'samples': len(X)
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e),
                'fallback': self._fallback_train(signal_data)
            }
    
    def _fallback_train(self, signal_data: List[float]) -> Dict:
        """
        Fallback training when TensorFlow is not available
        """
        if len(signal_data) < 20:
            return {'status': 'insufficient_data', 'message': 'Need more data'}
        
        # Simple moving average for fallback
        self.fallback_predictions = deque(signal_data[-20:], maxlen=20)
        self.is_trained = True
        
        return {
            'status': 'fallback',
            'message': 'Using moving average predictor (no TensorFlow)',
            'accuracy': 0.7
        }
    
    def predict(self, recent_signals: List[float]) -> Dict:
        """
        Predict future signal values
        """
        if len(recent_signals) < self.sequence_length:
            return {
                'prediction': [0.5] * self.prediction_horizon,
                'confidence': 0.0,
                'status': 'insufficient_data',
                'trend': 'unknown'
            }
        
        # Use TensorFlow model if available and trained
        if TF_AVAILABLE and self.model is not None and self.is_trained:
            try:
                X = np.array(recent_signals[-self.sequence_length:]).reshape(1, self.sequence_length, 1)
                prediction = self.model.predict(X, verbose=0)  # type: ignore
                pred_values = prediction[0].tolist()
                
                # Calculate confidence
                confidence = min(0.95, 0.5 + len(self.accuracy_history) * 0.01)
                if self.accuracy_history:
                    confidence = min(0.95, 0.5 + np.mean(self.accuracy_history) * 0.4)
                
                # Determine trend
                if len(pred_values) > 1:
                    if pred_values[-1] > pred_values[0] * 1.05:
                        trend = 'improving'
                    elif pred_values[-1] < pred_values[0] * 0.95:
                        trend = 'degrading'
                    else:
                        trend = 'stable'
                else:
                    trend = 'unknown'
                
                result = {
                    'prediction': pred_values,
                    'confidence': float(confidence),
                    'status': 'success',
                    'trend': trend,
                    'horizon': self.prediction_horizon
                }
                
                self.prediction_history.append(result)
                return result
                
            except Exception as e:
                # Fall back to simple prediction
                return self._fallback_predict(recent_signals)
        
        # Fallback prediction
        return self._fallback_predict(recent_signals)
    
    def _fallback_predict(self, recent_signals: List[float]) -> Dict:
        """
        Simple fallback prediction when model is not available
        """
        if len(recent_signals) < 5:
            return {
                'prediction': [0.5] * self.prediction_horizon,
                'confidence': 0.3,
                'status': 'fallback',
                'trend': 'unknown'
            }
        
        # Simple moving average with trend
        last_5 = recent_signals[-5:]
        mean = np.mean(last_5)
        trend = (last_5[-1] - last_5[0]) / max(1, abs(last_5[0]))
        
        # Predict future values with trend
        predictions = []
        for i in range(self.prediction_horizon):
            next_val = mean + trend * (i + 1) * 0.1
            predictions.append(max(0.05, min(0.95, next_val)))
        
        # Determine trend direction
        if len(predictions) > 1:
            if predictions[-1] > predictions[0] * 1.03:
                trend_dir = 'improving'
            elif predictions[-1] < predictions[0] * 0.97:
                trend_dir = 'degrading'
            else:
                trend_dir = 'stable'
        else:
            trend_dir = 'unknown'
        
        result = {
            'prediction': predictions,
            'confidence': 0.5,
            'status': 'fallback',
            'trend': trend_dir,
            'horizon': self.prediction_horizon
        }
        
        self.prediction_history.append(result)
        return result
    
    def predict_jamming_probability(self, recent_signals: List[float]) -> float:
        """
        Predict probability of jamming based on signal trend
        """
        if len(recent_signals) < 10:
            return 0.0
        
        # Get prediction
        pred_result = self.predict(recent_signals)
        
        if pred_result['status'] == 'insufficient_data':
            return 0.0
        
        predictions = pred_result['prediction']
        recent_avg = np.mean(recent_signals[-5:])
        
        # If predicted signal drops below threshold, jamming is likely
        if predictions and predictions[0] < 0.3:
            base_prob = 0.7
        elif predictions and predictions[0] < 0.5:
            base_prob = 0.4
        else:
            base_prob = 0.1
        
        # Adjust based on trend
        if pred_result['trend'] == 'degrading':
            base_prob += 0.2
        elif pred_result['trend'] == 'improving':
            base_prob -= 0.1
        
        # Check if signal is already dropping
        if len(recent_signals) > 5 and recent_signals[-1] < recent_signals[-5] * 0.8:
            base_prob += 0.2
        
        return min(1.0, max(0.0, base_prob))
    
    def get_stats(self) -> Dict:
        """
        Get predictor statistics
        """
        return {
            'is_trained': self.is_trained,
            'tensorflow_available': TF_AVAILABLE,
            'model_type': 'LSTM' if TF_AVAILABLE else 'Moving Average (Fallback)',
            'sequence_length': self.sequence_length,
            'prediction_horizon': self.prediction_horizon,
            'prediction_count': len(self.prediction_history),
            'accuracy': np.mean(self.accuracy_history) if self.accuracy_history else 0.0
        }


# === DEMONSTRATION ===
def demonstrate_deep_predictor():
    """
    Demonstrate the Deep Signal Predictor
    """
    print("=" * 60)
    print("🧠 RAVEN-NET Deep Signal Predictor Demo")
    print("=" * 60)
    
    # Generate synthetic signal data
    np.random.seed(42)
    t = np.linspace(0, 10, 200)
    signal = 0.8 + 0.15 * np.sin(t) + 0.05 * np.random.randn(len(t))
    
    # Add a drop (simulating jamming)
    signal[100:130] *= 0.4
    signal_list = signal.tolist()
    
    print(f"\n[1] Generated {len(signal_list)} signal samples")
    print(f"    Min: {min(signal_list):.3f}")
    print(f"    Max: {max(signal_list):.3f}")
    print(f"    Mean: {np.mean(signal_list):.3f}")
    
    # Create predictor
    predictor = DeepSignalPredictor(sequence_length=20, prediction_horizon=5)
    
    print(f"\n[2] Predictor Configuration:")
    print(f"    Sequence Length: {predictor.sequence_length}")
    print(f"    Prediction Horizon: {predictor.prediction_horizon}")
    print(f"    TensorFlow Available: {TF_AVAILABLE}")
    
    # Train
    print("\n[3] Training Predictor...")
    train_result = predictor.train(signal_list[:150], epochs=30)
    print(f"    Status: {train_result.get('status', 'unknown')}")
    if 'accuracy' in train_result:
        print(f"    Accuracy: {train_result['accuracy']:.3f}")
    
    # Predict
    print("\n[4] Predicting Future Signal...")
    recent = signal_list[-30:]
    prediction = predictor.predict(recent)
    
    print(f"    Status: {prediction['status']}")
    print(f"    Trend: {prediction['trend']}")
    print(f"    Confidence: {prediction['confidence']:.3f}")
    print(f"    Predictions: {[f'{p:.3f}' for p in prediction['prediction']]}")
    
    # Jamming probability
    jam_prob = predictor.predict_jamming_probability(recent)
    print(f"\n[5] Jamming Probability: {jam_prob*100:.1f}%")
    
    # Stats
    print("\n[6] Predictor Statistics:")
    stats = predictor.get_stats()
    for key, value in stats.items():
        print(f"    {key}: {value}")
    
    print("\n✅ Deep Signal Predictor Demonstration Complete!")


if __name__ == "__main__":
    demonstrate_deep_predictor()