"""
Routing AI - AI-powered route optimization and path selection
RAVEN-NET Intelligent Routing Module
"""

import time
import random
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict


class RouteType(Enum):
    """Types of routing strategies"""
    DIRECT = "direct"
    ADAPTIVE = "adaptive"
    REDUNDANT = "redundant"
    ENERGY_AWARE = "energy_aware"
    LOAD_BALANCED = "load_balanced"
    MIN_LATENCY = "min_latency"
    MAX_THROUGHPUT = "max_throughput"


@dataclass
class RouteMetrics:
    """Metrics for a communication route"""
    path: List[int]
    total_latency: float
    total_bandwidth: float
    packet_loss: float
    hop_count: int
    reliability: float
    energy_cost: float
    score: float = 0.0


@dataclass
class LinkState:
    """Current state of a communication link"""
    source: int
    destination: int
    rssi: float
    snr: float
    packet_loss: float
    latency: float
    bandwidth: float
    energy_consumption: float
    timestamp: float
    is_active: bool = True
    quality_score: float = 0.0


class RoutingAI:
    """
    AI-powered routing engine with multiple optimization strategies
    Uses machine learning concepts for intelligent path selection
    """
    
    def __init__(self):
        self.routing_table = {}
        self.path_history = []
        self.link_state_history = []
        self.optimization_history = []
        
        # Routing parameters
        self.min_hop_weight = 0.20
        self.min_latency_weight = 0.25
        self.max_bandwidth_weight = 0.15
        self.min_loss_weight = 0.25
        self.min_energy_weight = 0.15
        
        # Learning parameters
        self.learning_rate = 0.1
        self.exploration_rate = 0.2
        self.reward_discount = 0.9
        
        # Q-learning table
        self.q_table = defaultdict(lambda: defaultdict(float))
        
        # Performance tracking
        self.route_attempts = 0
        self.route_successes = 0
        self.average_latency = 0
        self.average_loss = 0
        
    def optimize(self, routing_table: Dict, link_metrics: Dict) -> Dict:
        """
        Main optimization method - selects best routes
        
        Args:
            routing_table: Current routing table
            link_metrics: Current link metrics
            
        Returns:
            Optimized routing decisions
        """
        self.route_attempts += 1
        
        optimized = {}
        destinations = list(routing_table.keys())
        
        for dest in destinations:
            # Get available paths
            paths = self._get_available_paths(routing_table, dest)
            
            if not paths:
                optimized[dest] = {
                    'status': 'no_path_available',
                    'recommended': None
                }
                continue
                
            # Calculate scores for each path
            scored_paths = self._score_paths(paths, link_metrics, dest)
            
            # Select best path using exploration vs exploitation
            best_path = self._select_path(scored_paths, dest)
            
            # Update Q-learning
            self._update_q_learning(dest, best_path, scored_paths)
            
            # Store optimized route
            optimized[dest] = {
                'status': 'success',
                'recommended': best_path['path'],
                'score': best_path['score'],
                'metrics': best_path['metrics'],
                'alternative_paths': [p['path'] for p in scored_paths[1:3]] if len(scored_paths) > 1 else []
            }
            
        # Update routing table
        self._update_routing_table(optimized)
        
        # Update history
        self.optimization_history.append({
            'timestamp': time.time(),
            'optimized': optimized,
            'num_destinations': len(destinations)
        })
        
        self.route_successes += 1
        
        return optimized
    
    def _get_available_paths(self, routing_table: Dict, destination: int) -> List[List[int]]:
        """
        Get all available paths to destination
        """
        paths = []
        
        if destination in routing_table:
            entry = routing_table[destination]
            if 'path' in entry and entry['path']:
                paths.append(entry['path'])
            elif 'next_hop' in entry:
                paths.append([entry['next_hop']])
                
        # Add alternative paths if available
        if 'alternatives' in routing_table.get(destination, {}):
            for alt in routing_table[destination]['alternatives']:
                if alt not in paths:
                    paths.append(alt)
                    
        return paths
    
    def _score_paths(self, paths: List[List[int]], link_metrics: Dict, destination: int) -> List[Dict]:
        """
        Score each path using multiple criteria
        """
        scored_paths = []
        
        for path in paths:
            if not path:
                continue
                
            # Calculate metrics for this path
            metrics = self._evaluate_path(path, link_metrics, destination)
            
            # Calculate weighted score
            score = self._calculate_weighted_score(metrics)
            
            scored_paths.append({
                'path': path,
                'metrics': metrics,
                'score': score
            })
            
        # Sort by score (highest first)
        scored_paths.sort(key=lambda x: x['score'], reverse=True)
        
        return scored_paths
    
    def _evaluate_path(self, path: List[int], link_metrics: Dict, destination: int) -> RouteMetrics:
        """
        Evaluate a specific path
        """
        total_latency = 0
        total_bandwidth = float('inf')
        total_packet_loss = 0
        total_energy = 0
        hop_count = len(path)
        reliability = 1.0
        
        # If path is empty or just has one node (current node), use direct metrics
        if len(path) <= 1:
            # Direct link to destination
            if destination in link_metrics:
                metric = link_metrics[destination]
                if hasattr(metric, 'latency'):
                    total_latency = metric.latency
                if hasattr(metric, 'throughput'):
                    total_bandwidth = metric.throughput
                if hasattr(metric, 'packet_loss'):
                    total_packet_loss = metric.packet_loss
                reliability = 1 - total_packet_loss
                total_energy = total_latency * 0.1
            return RouteMetrics(
                path=path,
                total_latency=total_latency,
                total_bandwidth=total_bandwidth,
                packet_loss=total_packet_loss,
                hop_count=hop_count,
                reliability=reliability,
                energy_cost=total_energy,
                score=0
            )
            
        # Evaluate each hop in the path
        for i in range(len(path) - 1):
            src = path[i]
            dst = path[i + 1]
            
            # Find metrics for this link
            if dst in link_metrics:
                metric = link_metrics[dst]
                if hasattr(metric, 'latency'):
                    total_latency += metric.latency
                if hasattr(metric, 'throughput'):
                    total_bandwidth = min(total_bandwidth, metric.throughput)
                if hasattr(metric, 'packet_loss'):
                    total_packet_loss += metric.packet_loss
                reliability *= (1 - total_packet_loss)
                total_energy += total_latency * 0.1
                
        return RouteMetrics(
            path=path,
            total_latency=total_latency,
            total_bandwidth=total_bandwidth,
            packet_loss=min(1, total_packet_loss),
            hop_count=hop_count,
            reliability=reliability,
            energy_cost=total_energy,
            score=0
        )
    
    def _calculate_weighted_score(self, metrics: RouteMetrics) -> float:
        """
        Calculate weighted score for route metrics
        """
        # Normalize metrics to 0-1 range
        latency_score = max(0, 1 - (metrics.total_latency / 200))
        bandwidth_score = min(1, metrics.total_bandwidth / 100) if metrics.total_bandwidth != float('inf') else 1.0
        loss_score = 1 - metrics.packet_loss
        hop_score = 1 / (metrics.hop_count + 1)
        energy_score = 1 - (metrics.energy_cost / 50)
        reliability_score = metrics.reliability
        
        # Weighted average
        score = (
            latency_score * self.min_latency_weight +
            bandwidth_score * self.max_bandwidth_weight +
            loss_score * self.min_loss_weight +
            hop_score * self.min_hop_weight +
            energy_score * self.min_energy_weight +
            reliability_score * 0.1  # Additional reliability weight
        )
        
        # Apply penalties
        if metrics.packet_loss > 0.5:
            score *= 0.7  # Heavy penalty for high packet loss
            
        if metrics.hop_count > 5:
            score *= 0.9  # Penalty for too many hops
            
        return max(0, min(1, score))
    
    def _select_path(self, scored_paths: List[Dict], destination: int) -> Dict:
        """
        Select best path using exploration vs exploitation
        """
        if not scored_paths:
            return {'path': [], 'score': 0, 'metrics': None}
            
        # Exploration: try random path (for learning)
        if random.random() < self.exploration_rate:
            # Choose a random path (weighted towards better paths)
            weights = [p['score'] + 0.1 for p in scored_paths]
            total = sum(weights)
            if total > 0:
                probabilities = [w / total for w in weights]
                selected = np.random.choice(len(scored_paths), p=probabilities)
            else:
                selected = random.randint(0, len(scored_paths) - 1)
            return scored_paths[selected]
            
        # Exploitation: choose best path
        return scored_paths[0]
    
    def _update_q_learning(self, destination: int, selected_path: Dict, all_paths: List[Dict]):
        """
        Update Q-learning table based on path performance
        """
        if not selected_path or selected_path['score'] == 0:
            return
            
        # Get current state
        state = str(destination)
        path_tuple = tuple(selected_path['path'])
        
        # Calculate reward
        reward = selected_path['score']
        
        # Update Q-value
        current_q = self.q_table[state][path_tuple]
        max_future_q = 0
        
        # Add exploration bonus
        exploration_bonus = 0.05 * (1 - reward)
        
        # Update Q-value
        new_q = (1 - self.learning_rate) * current_q + self.learning_rate * (reward + self.reward_discount * max_future_q + exploration_bonus)
        self.q_table[state][path_tuple] = new_q
        
        # Update other paths (negative reinforcement)
        for path in all_paths:
            if tuple(path['path']) != path_tuple:
                p_tuple = tuple(path['path'])
                if p_tuple in self.q_table[state]:
                    self.q_table[state][p_tuple] *= 0.99
    
    def _update_routing_table(self, optimized: Dict):
        """
        Update the routing table with optimized routes
        """
        for dest, data in optimized.items():
            if data['status'] == 'success':
                if dest not in self.routing_table:
                    self.routing_table[dest] = {}
                self.routing_table[dest]['optimized_path'] = data['recommended']
                self.routing_table[dest]['score'] = data['score']
                self.routing_table[dest]['alternatives'] = data.get('alternative_paths', [])
                self.routing_table[dest]['timestamp'] = time.time()
    
    def score_path(self, paths: List[Dict]) -> Dict:
        """
        Score multiple paths and return best one
        """
        if not paths:
            return {'best': None, 'score': 0}
            
        scored = []
        for path in paths:
            # Extract metrics from path dictionary
            quality = path.get('quality', 0.5)
            hops = path.get('hops', 10)
            latency = path.get('latency', 50)
            loss = path.get('packet_loss', 0.3)
            
            # Calculate score
            score = (quality * 100) - (hops * 5) - (latency * 0.5) - (loss * 50)
            
            scored.append({
                'path': path,
                'score': score,
                'metrics': {
                    'quality': quality,
                    'hops': hops,
                    'latency': latency,
                    'packet_loss': loss
                }
            })
            
        # Sort by score
        scored.sort(key=lambda x: x['score'], reverse=True)
        
        best = scored[0] if scored else None
        
        return {
            'best': best['path'] if best else None,
            'score': best['score'] if best else 0,
            'all_scores': scored,
            'ranking': [s['path'] for s in scored]
        }
    
    def get_optimal_path(self, source: int, destination: int, link_metrics: Dict) -> Dict:
        """
        Get optimal path between source and destination
        """
        # Check if we have a stored optimal path
        if destination in self.routing_table:
            entry = self.routing_table[destination]
            if 'optimized_path' in entry and entry['optimized_path']:
                # Verify path is still valid
                path = entry['optimized_path']
                if self._is_path_valid(path, link_metrics):
                    return {
                        'path': path,
                        'score': entry.get('score', 0.5),
                        'source': 'cache'
                    }
                    
        # Fall back to direct routing
        if destination in link_metrics:
            metric = link_metrics[destination]
            score = 1 - getattr(metric, 'packet_loss', 0.3)
            return {
                'path': [destination],
                'score': score,
                'source': 'direct'
            }
            
        return {
            'path': [],
            'score': 0,
            'source': 'none'
        }
    
    def _is_path_valid(self, path: List[int], link_metrics: Dict) -> bool:
        """
        Check if a path is still valid
        """
        if not path:
            return False
            
        # Check each link in the path
        for node in path:
            if node not in link_metrics:
                return False
                
        # Check quality
        for node in path:
            metric = link_metrics[node]
            if hasattr(metric, 'packet_loss'):
                if metric.packet_loss > 0.8:
                    return False
                    
        return True
    
    def recommend_frequency(self, interference_level: float, current_channel: float) -> Dict:
        """
        Recommend frequency channel based on interference
        """
        channels = [2.4, 2.42, 2.44, 2.46, 2.48]
        
        if interference_level > 0.7:
            # High interference - move far from current
            available = [ch for ch in channels if abs(ch - current_channel) > 0.04]
            if available:
                recommended = random.choice(available)
            else:
                recommended = random.choice([ch for ch in channels if ch != current_channel])
            confidence = 0.8
        elif interference_level > 0.4:
            # Medium interference - move slightly
            available = [ch for ch in channels if abs(ch - current_channel) > 0.02]
            if available:
                recommended = random.choice(available)
            else:
                recommended = random.choice([ch for ch in channels if ch != current_channel])
            confidence = 0.6
        else:
            # Low interference - stay or random
            if random.random() < 0.3:
                recommended = random.choice([ch for ch in channels if ch != current_channel])
            else:
                recommended = current_channel
            confidence = 0.9
            
        return {
            'recommended_channel': recommended,
            'current_channel': current_channel,
            'interference_level': interference_level,
            'confidence': confidence,
            'action': 'switch' if recommended != current_channel else 'maintain'
        }
    
    def get_performance_stats(self) -> Dict:
        """
        Get routing performance statistics
        """
        if self.route_attempts == 0:
            return {
                'success_rate': 0,
                'average_latency': 0,
                'average_loss': 0,
                'total_attempts': 0,
                'total_successes': 0
            }
            
        success_rate = self.route_successes / self.route_attempts
        
        return {
            'success_rate': success_rate,
            'average_latency': self.average_latency,
            'average_loss': self.average_loss,
            'total_attempts': self.route_attempts,
            'total_successes': self.route_successes,
            'q_table_size': len(self.q_table),
            'optimization_count': len(self.optimization_history)
        }
    
    def get_routing_advice(self, current_state: Dict) -> Dict:
        """
        Get routing advice based on current state
        """
        advice = {
            'timestamp': time.time(),
            'recommendations': [],
            'warnings': []
        }
        
        signal_quality = current_state.get('signal_quality', 0.5)
        packet_loss = current_state.get('packet_loss', 0)
        latency = current_state.get('latency', 50)
        neighbors = current_state.get('neighbor_count', 0)
        
        # Signal quality advice
        if signal_quality < 0.3:
            advice['recommendations'].append("Increase transmission power or move closer")
            advice['warnings'].append("Poor signal quality - action recommended")
        elif signal_quality < 0.5:
            advice['recommendations'].append("Monitor signal quality - consider repositioning")
            
        # Packet loss advice
        if packet_loss > 0.5:
            advice['recommendations'].append("High packet loss - switch to backup route")
            advice['warnings'].append("Critical packet loss detected")
        elif packet_loss > 0.3:
            advice['recommendations'].append("Moderate packet loss - consider alternative path")
            
        # Latency advice
        if latency > 100:
            advice['recommendations'].append("High latency - choose less congested path")
        elif latency > 200:
            advice['recommendations'].append("Very high latency - immediate action required")
            
        # Neighbor advice
        if neighbors < 2:
            advice['recommendations'].append("Low neighbor count - swarm connectivity at risk")
            
        return advice
    
    def reset(self):
        """
        Reset routing AI state
        """
        self.routing_table = {}
        self.path_history = []
        self.link_state_history = []
        self.optimization_history = []
        self.q_table = defaultdict(lambda: defaultdict(float))
        self.route_attempts = 0
        self.route_successes = 0
        self.average_latency = 0
        self.average_loss = 0


# === DEMONSTRATION ===
def demonstrate_routing_ai():
    """
    Demonstrate the Routing AI with example scenarios
    """
    print("=" * 60)
    print("RAVEN-NET Routing AI Demonstration")
    print("=" * 60)
    
    # Initialize Routing AI
    routing_ai = RoutingAI()
    
    # Create sample link metrics
    class LinkMetric:
        def __init__(self, latency, throughput, packet_loss):
            self.latency = latency
            self.throughput = throughput
            self.packet_loss = packet_loss
    
    link_metrics = {
        1: LinkMetric(10, 90, 0.02),
        2: LinkMetric(25, 75, 0.08),
        3: LinkMetric(40, 60, 0.15),
        4: LinkMetric(15, 85, 0.05),
        5: LinkMetric(30, 70, 0.10)
    }
    
    # Sample routing table
    routing_table = {
        1: {'path': [1], 'alternatives': [[2, 1]]},
        2: {'path': [2], 'alternatives': [[1, 2], [3, 2]]},
        3: {'path': [3], 'alternatives': [[2, 3], [4, 3]]},
        4: {'path': [4], 'alternatives': [[5, 4]]},
        5: {'path': [5], 'alternatives': [[1, 5], [2, 5]]}
    }
    
    print("\n[1] Initial Routing Optimization")
    print("-" * 40)
    
    optimized = routing_ai.optimize(routing_table, link_metrics)
    
    for dest, data in optimized.items():
        if data['status'] == 'success':
            print(f"  Destination {dest}:")
            print(f"    Path: {data['recommended']}")
            print(f"    Score: {data['score']:.3f}")
            if data['alternative_paths']:
                print(f"    Alternatives: {data['alternative_paths']}")
    
    print("\n[2] Path Scoring")
    print("-" * 40)
    
    test_paths = [
        {'quality': 0.9, 'hops': 2, 'latency': 20, 'packet_loss': 0.05},
        {'quality': 0.7, 'hops': 1, 'latency': 15, 'packet_loss': 0.10},
        {'quality': 0.5, 'hops': 3, 'latency': 35, 'packet_loss': 0.08}
    ]
    
    result = routing_ai.score_path(test_paths)
    print(f"  Best path score: {result['score']:.2f}")
    print(f"  Ranking: {len(result['ranking'])} paths ranked")
    
    print("\n[3] Frequency Recommendation")
    print("-" * 40)
    
    for interference in [0.3, 0.5, 0.8]:
        recommendation = routing_ai.recommend_frequency(interference, 2.4)
        print(f"  Interference: {interference:.1f}")
        print(f"    Recommended: {recommendation['recommended_channel']} GHz")
        print(f"    Action: {recommendation['action']}")
        print(f"    Confidence: {recommendation['confidence']:.2f}")
        
    print("\n[4] Routing Advice")
    print("-" * 40)
    
    current_state = {
        'signal_quality': 0.35,
        'packet_loss': 0.45,
        'latency': 120,
        'neighbor_count': 1
    }
    
    advice = routing_ai.get_routing_advice(current_state)
    print("  Warnings:")
    for warning in advice['warnings']:
        print(f"    ⚠️ {warning}")
    print("  Recommendations:")
    for rec in advice['recommendations']:
        print(f"    → {rec}")
        
    print("\n[5] Performance Statistics")
    print("-" * 40)
    
    stats = routing_ai.get_performance_stats()
    print(f"  Success Rate: {stats['success_rate']*100:.1f}%")
    print(f"  Total Attempts: {stats['total_attempts']}")
    print(f"  Total Successes: {stats['total_successes']}")
    print(f"  Q-Table Size: {stats['q_table_size']}")
    
    print("\n✅ Routing AI Demonstration Complete!")


if __name__ == "__main__":
    demonstrate_routing_ai()