"""
Reinforcement Learning Swarm Optimizer - DQN Agent
RAVEN-NET Advanced AI Module - Level 4 Enhancement
"""

# pyright: reportMissingModuleSource=false
# pyright: reportMissingImports=false
# pyright: reportAttributeAccessIssue=false
# pyright: reportArgumentType=false
# pyright: reportOptionalMemberAccess=false

import numpy as np
import random
import time
from collections import deque
from typing import Dict, List, Tuple, Any, Optional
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
    print("⚠️ TensorFlow not installed. Using fallback RL agent.")
    print(f"   Error: {e}")
    print("📦 Install with: pip install tensorflow")

class RLSwarmOptimizer:
    """
    Deep Q-Network (DQN) for Swarm Communication Optimization
    Learns optimal decisions through trial and error
    """
    
    def __init__(self, state_size: int = 12, action_size: int = 8):
        self.state_size = state_size
        self.action_size = action_size
        
        # Action definitions
        self.actions = [
            'maintain',           # 0
            'switch_channel',     # 1
            'increase_power',     # 2
            'decrease_power',     # 3
            'use_relay',          # 4
            'change_route',       # 5
            'activate_fallback',  # 6
            'change_topology'     # 7
        ]
        
        # DQN hyperparameters
        self.memory = deque(maxlen=10000)
        self.gamma = 0.95          # Discount factor
        self.epsilon = 1.0         # Exploration rate
        self.epsilon_min = 0.01
        self.epsilon_decay = 0.995
        self.learning_rate = 0.001
        self.batch_size = 32
        
        # Neural networks
        self.model = None
        self.target_model = None
        
        # Build models if TensorFlow available
        if TF_AVAILABLE:
            try:
                self.model = self._build_model()
                self.target_model = self._build_model()
                self._update_target_model()
                print("✅ DQN models built successfully")
            except Exception as e:
                self.model = None
                self.target_model = None
                print(f"⚠️ Could not build DQN models: {e}")
                print("ℹ️ Using Q-Table fallback")
                self.q_table = {}
        else:
            # Fallback Q-table
            self.q_table = {}
            print("ℹ️ Using Q-Table fallback")
        
        # Training stats
        self.training_episodes = 0
        self.total_rewards = 0
        self.episode_rewards = []
        
        # State history for fallback
        self.state_history = deque(maxlen=100)
        
        print(f"🤖 RL Swarm Optimizer initialized")
        print(f"   State Size: {state_size}")
        print(f"   Action Size: {action_size}")
        print(f"   TensorFlow Available: {TF_AVAILABLE}")
    
    def _build_model(self):
        """Build DQN neural network"""
        if not TF_AVAILABLE:
            return None
        
        try:
            model = models.Sequential([
                layers.Dense(128, activation='relu', input_dim=self.state_size),
                layers.Dropout(0.2),
                layers.Dense(128, activation='relu'),
                layers.Dropout(0.2),
                layers.Dense(64, activation='relu'),
                layers.Dense(self.action_size, activation='linear')
            ])
            
            model.compile(
                optimizer=keras.optimizers.Adam(learning_rate=self.learning_rate),  # type: ignore
                loss='mse'
            )
            
            return model
        except Exception as e:
            print(f"⚠️ Error building DQN model: {e}")
            return None
    
    def _update_target_model(self):
        """Update target network weights"""
        if TF_AVAILABLE and self.model is not None and self.target_model is not None:
            self.target_model.set_weights(self.model.get_weights())
    
    def remember(self, state: np.ndarray, action: int, reward: float, 
                 next_state: np.ndarray, done: bool):
        """Store experience in replay memory"""
        self.memory.append((state, action, reward, next_state, done))
        self.state_history.append(state)
    
    def act(self, state: np.ndarray, training: bool = True) -> int:
        """
        Choose action using epsilon-greedy policy
        """
        # Exploration
        if training and random.random() <= self.epsilon:
            return random.randrange(self.action_size)
        
        # Exploitation
        if TF_AVAILABLE and self.model is not None:
            try:
                act_values = self.model.predict(state.reshape(1, -1), verbose=0)  # type: ignore
                return int(np.argmax(act_values[0]))
            except Exception as e:
                return self._fallback_act(state)
        else:
            return self._fallback_act(state)
    
    def _fallback_act(self, state: np.ndarray) -> int:
        """
        Fallback action selection without neural network
        """
        state_tuple = tuple(state.flatten())
        
        if state_tuple in self.q_table:
            # Choose best action from Q-table
            actions = self.q_table[state_tuple]
            return max(actions, key=actions.get)
        else:
            # Random action
            return random.randrange(self.action_size)
    
    def replay(self, batch_size: Optional[int] = None) -> Dict:
        """
        Train model on experiences from replay memory
        """
        if batch_size is None:
            batch_size = self.batch_size
        
        if len(self.memory) < batch_size:
            return {'status': 'insufficient_memory', 'samples': len(self.memory)}
        
        # Use TensorFlow if available
        if TF_AVAILABLE and self.model is not None:
            return self._tf_replay(batch_size)
        else:
            return self._fallback_replay(batch_size)
    
    def _tf_replay(self, batch_size: int) -> Dict:
        """TensorFlow-based replay"""
        try:
            minibatch = random.sample(self.memory, batch_size)
            
            states = np.zeros((batch_size, self.state_size))
            targets = np.zeros((batch_size, self.action_size))
            
            for i, (state, action, reward, next_state, done) in enumerate(minibatch):
                target = reward
                if not done:
                    target = reward + self.gamma * np.amax(
                        self.target_model.predict(next_state.reshape(1, -1), verbose=0)  # type: ignore
                    )
                
                target_f = self.model.predict(state.reshape(1, -1), verbose=0)  # type: ignore
                target_f[0][action] = target
                
                states[i] = state
                targets[i] = target_f
            
            # Train the model
            history = self.model.fit(states, targets, epochs=1, verbose=0)  # type: ignore
            
            loss = history.history['loss'][0]
            
            # Decay epsilon
            if self.epsilon > self.epsilon_min:
                self.epsilon *= self.epsilon_decay
            
            self.training_episodes += 1
            
            return {
                'status': 'success',
                'loss': loss,
                'epsilon': self.epsilon,
                'batch_size': batch_size,
                'memory_size': len(self.memory)
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }
    
    def _fallback_replay(self, batch_size: int) -> Dict:
        """
        Fallback Q-learning update
        """
        if len(self.memory) < batch_size:
            return {'status': 'insufficient_memory'}
        
        minibatch = random.sample(self.memory, batch_size)
        
        for state, action, reward, next_state, done in minibatch:
            state_tuple = tuple(state.flatten())
            next_tuple = tuple(next_state.flatten())
            
            # Initialize Q-values for state
            if state_tuple not in self.q_table:
                self.q_table[state_tuple] = {a: 0.0 for a in range(self.action_size)}
            
            # Get current Q-value
            current_q = self.q_table[state_tuple][action]
            
            # Calculate target
            if done:
                target = reward
            else:
                # Max Q-value for next state
                if next_tuple not in self.q_table:
                    self.q_table[next_tuple] = {a: 0.0 for a in range(self.action_size)}
                max_next_q = max(self.q_table[next_tuple].values())
                target = reward + self.gamma * max_next_q
            
            # Update Q-value
            self.q_table[state_tuple][action] = current_q + 0.1 * (target - current_q)
        
        # Decay epsilon
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
        
        self.training_episodes += 1
        
        return {
            'status': 'fallback',
            'epsilon': self.epsilon,
            'memory_size': len(self.memory),
            'q_table_size': len(self.q_table)
        }
    
    def get_best_action(self, state: np.ndarray) -> Dict:
        """
        Get the best action for a state
        """
        action_idx = self.act(state, training=False)
        action_name = self.actions[action_idx]
        
        # Get confidence
        if TF_AVAILABLE and self.model is not None:
            try:
                q_values = self.model.predict(state.reshape(1, -1), verbose=0)  # type: ignore
                confidence = float(q_values[action_idx] / (np.sum(q_values) + 0.001))
            except:
                confidence = 0.5
        else:
            state_tuple = tuple(state.flatten())
            if state_tuple in self.q_table:
                q_values = list(self.q_table[state_tuple].values())
                confidence = q_values[action_idx] / (sum(q_values) + 0.001)
            else:
                confidence = 0.5
        
        return {
            'action_idx': action_idx,
            'action_name': action_name,
            'confidence': min(1.0, confidence),
            'epsilon': self.epsilon
        }
    
    def get_reward(self, previous_state: np.ndarray, action: int, 
                   current_state: np.ndarray) -> float:
        """
        Calculate reward for an action
        """
        # Extract metrics from state
        prev_rssi = previous_state[0]
        curr_rssi = current_state[0]
        prev_loss = previous_state[1]
        curr_loss = current_state[1]
        prev_latency = previous_state[2]
        curr_latency = current_state[2]
        jam_prob = current_state[11]
        
        # Base reward
        reward = 0.0
        
        # RSSI improved
        if curr_rssi > prev_rssi:
            reward += 20.0
        else:
            reward -= 10.0
        
        # Packet loss decreased
        if curr_loss < prev_loss:
            reward += 15.0
        else:
            reward -= 10.0
        
        # Latency decreased
        if curr_latency < prev_latency:
            reward += 10.0
        else:
            reward -= 5.0
        
        # Jamming probability decreased
        if jam_prob < 0.3:
            reward += 25.0
        elif jam_prob < 0.5:
            reward += 5.0
        else:
            reward -= 20.0
        
        # Action-specific rewards
        if action == 0:  # maintain
            reward += 1.0
        elif action == 1:  # switch_channel
            reward += 5.0
        elif action == 2:  # increase_power
            reward += 2.0
        elif action == 3:  # decrease_power
            reward += 2.0
        elif action == 4:  # use_relay
            reward += 8.0
        elif action == 5:  # change_route
            reward += 10.0
        elif action == 6:  # activate_fallback
            reward += 15.0
        elif action == 7:  # change_topology
            reward += 12.0
        
        return reward
    
    def get_state(self, drone_data: Dict) -> np.ndarray:
        """
        Convert drone data to state vector
        """
        rssi = drone_data.get('rssi', 0.5)
        packet_loss = drone_data.get('packet_loss', 0.0)
        latency = drone_data.get('latency', 50.0) / 200.0
        snr = drone_data.get('snr', 0.5)
        throughput = drone_data.get('throughput', 50.0) / 100.0
        interference = drone_data.get('interference', 0.0)
        battery = drone_data.get('battery', 80.0) / 100.0
        neighbors = drone_data.get('neighbor_count', 0) / 10.0
        distance = drone_data.get('distance', 0) / 1000.0
        node_density = drone_data.get('node_density', 0.5)
        signal_trend = drone_data.get('signal_trend', 0.0)
        jam_prob = drone_data.get('jam_probability', 0.0)
        
        return np.array([
            rssi, packet_loss, latency, snr, throughput,
            interference, battery, neighbors,
            distance, node_density, signal_trend, jam_prob
        ])
    
    def update_state_history(self, state: np.ndarray):
        """Store state for trend analysis"""
        self.state_history.append(state)
    
    def get_optimal_decision(self, drone_data: Dict) -> Dict:
        """
        Get optimal decision for a drone
        """
        state = self.get_state(drone_data)
        best_action = self.get_best_action(state)
        
        # Get explanation
        explanation = self._explain_decision(state, best_action)
        
        return {
            'state': state.tolist(),
            'action': best_action['action_name'],
            'action_idx': best_action['action_idx'],
            'confidence': best_action['confidence'],
            'explanation': explanation
        }
    
    def _explain_decision(self, state: np.ndarray, decision: Dict) -> str:
        """
        Provide explanation for decision
        """
        rssi = state[0]
        packet_loss = state[1]
        jam_prob = state[11]
        
        reasons = []
        
        if jam_prob > 0.7:
            reasons.append("High jamming probability detected")
        elif jam_prob > 0.4:
            reasons.append("Moderate jamming risk")
        
        if rssi < 0.3:
            reasons.append("Poor signal strength")
        elif rssi < 0.5:
            reasons.append("Weak signal")
        
        if packet_loss > 0.5:
            reasons.append("High packet loss")
        elif packet_loss > 0.3:
            reasons.append("Moderate packet loss")
        
        if not reasons:
            return "All systems normal. Recommended action: " + decision['action_name']
        else:
            return f"Based on: {', '.join(reasons)}. Recommended: {decision['action_name']}"
    
    def get_performance(self) -> Dict:
        """
        Get optimizer performance metrics
        """
        return {
            'episodes': self.training_episodes,
            'epsilon': self.epsilon,
            'memory_size': len(self.memory),
            'q_table_size': len(self.q_table) if not TF_AVAILABLE else 0,
            'avg_reward': np.mean(self.episode_rewards) if self.episode_rewards else 0,
            'tensorflow_available': TF_AVAILABLE
        }


# === DEMONSTRATION ===
def demonstrate_rl_optimizer():
    """
    Demonstrate the RL Swarm Optimizer
    """
    print("=" * 60)
    print("🤖 RAVEN-NET RL Swarm Optimizer Demo")
    print("=" * 60)
    
    # Create optimizer
    optimizer = RLSwarmOptimizer(state_size=12, action_size=8)
    
    # Simulate drone data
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
    
    print("\n[1] Getting Optimal Decision")
    print("-" * 40)
    
    decision = optimizer.get_optimal_decision(test_drone)
    print(f"  State: {[f'{x:.2f}' for x in decision['state'][:5]]}...")
    print(f"  Action: {decision['action']}")
    print(f"  Confidence: {decision['confidence']:.3f}")
    print(f"  Explanation: {decision['explanation']}")
    
    print("\n[2] Simulating RL Training")
    print("-" * 40)
    
    # Simulate training loop
    for episode in range(10):
        state = np.random.rand(12)
        action = random.randint(0, 7)
        next_state = np.random.rand(12)
        reward = random.uniform(-10, 30)
        
        optimizer.remember(state, action, reward, next_state, done=False)
    
    # Perform replay
    if len(optimizer.memory) > 0:
        result = optimizer.replay(batch_size=5)
        print(f"  Replay Status: {result.get('status', 'unknown')}")
        if 'loss' in result:
            print(f"  Loss: {result['loss']:.4f}")
        print(f"  Epsilon: {optimizer.epsilon:.3f}")
    
    print("\n[3] Performance Stats")
    print("-" * 40)
    
    stats = optimizer.get_performance()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print("\n✅ RL Swarm Optimizer Demonstration Complete!")


if __name__ == "__main__":
    demonstrate_rl_optimizer()