"""
Adaptive Routing - Dynamic Route Optimization
RAVEN-NET Adaptive Routing Module
"""

import time
import random
import math
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum


class RoutingMode(Enum):
    """Routing modes for different scenarios"""
    NORMAL = "normal"
    ADAPTIVE = "adaptive"
    REDUNDANT = "redundant"
    ENERGY_SAVING = "energy_saving"
    LOW_LATENCY = "low_latency"
    HIGH_THROUGHPUT = "high_throughput"
    FALLBACK = "fallback"


@dataclass
class RouteCandidate:
    """Candidate route for evaluation"""
    path: List[int]
    quality: float
    latency: float
    bandwidth: float
    packet_loss: float
    energy_cost: float
    stability: float
    score: float = 0.0
    selected: bool = False


class AdaptiveRouting:
    """
    Adaptive Routing Engine with dynamic path optimization
    """
    
    def __init__(self):
        self.routes: Dict[int, List[int]] = {}
        self.route_qualities: Dict[int, float] = {}
        self.adaptation_history: List[Dict] = []
        self.routing_mode = RoutingMode.NORMAL
        self.current_route = None
        
        # Adaptation parameters
        self.adaptation_threshold = 0.3
        self.quality_threshold = 0.4
        self.adaptation_interval = 5.0  # seconds
        self.last_adaptation = 0
        
        # Weights for scoring
        self.weights = {
            'quality': 0.30,
            'latency': 0.20,
            'bandwidth': 0.15,
            'packet_loss': 0.20,
            'energy': 0.10,
            'stability': 0.05
        }
        
        # Performance tracking
        self.total_adaptations = 0
        self.successful_adaptations = 0
        self.route_switches = 0
        
        # Candidate routes cache
        self.candidate_cache: Dict[int, List[RouteCandidate]] = {}
        self.cache_timeout = 3.0
        
    def optimize(self, signal_quality: float, swarm: List, link_metrics: Dict = None) -> Dict:
        """
        Optimize routing based on current conditions
        
        Args:
            signal_quality: Current signal quality
            swarm: List of drone nodes
            link_metrics: Current link metrics
            
        Returns:
            Optimized routing decisions
        """
        current_time = time.time()
        
        # Check if adaptation needed
        if current_time - self.last_adaptation < self.adaptation_interval:
            return {'status': 'no_adaptation_needed'}
            
        # Determine routing mode based on conditions
        self._determine_routing_mode(signal_quality)
        
        # Evaluate and adapt routes
        if link_metrics:
            self._adapt_routes(signal_quality, swarm, link_metrics)
            
        self.last_adaptation = current_time
        self.total_adaptations += 1
        
        # Update history
        self.adaptation_history.append({
            'timestamp': current_time,
            'mode': self.routing_mode.value,
            'signal_quality': signal_quality,
            'active_routes': len(self.routes)
        })
        
        # Generate optimization result
        result = self._generate_optimization_result(signal_quality, swarm)
        
        return result
    
    def _determine_routing_mode(self, signal_quality: float):
        """
        Determine routing mode based on signal quality
        """
        if signal_quality < 0.2:
            self.routing_mode = RoutingMode.FALLBACK
        elif signal_quality < 0.3:
            self.routing_mode = RoutingMode.REDUNDANT
        elif signal_quality < 0.5:
            self.routing_mode = RoutingMode.ADAPTIVE
        elif signal_quality < 0.7:
            self.routing_mode = RoutingMode.NORMAL
        else:
            self.routing_mode = RoutingMode.NORMAL
            
    def _adapt_routes(self, signal_quality: float, swarm: List, link_metrics: Dict):
        """
        Adapt routes based on current conditions
        """
        optimized_routes = {}
        
        for node in swarm:
            if node.node_id != 0:  # Skip self
                # Evaluate route quality
                quality = self._evaluate_route(node.node_id, link_metrics)
                
                # Decide action
                if quality < self.quality_threshold:
                    # Find alternative route
                    alternative = self._find_alternative(node, swarm, link_metrics)
                    if alternative:
                        self.routes[node.node_id] = alternative.path
                        self.route_qualities[node.node_id] = alternative.score
                        self.route_switches += 1
                        
        # Apply redundant routing if needed
        if self.routing_mode == RoutingMode.REDUNDANT:
            self._apply_redundant_routing(swarm)
            
        # Apply fallback if needed
        if self.routing_mode == RoutingMode.FALLBACK:
            self._apply_fallback_routing(swarm)
            
    def _evaluate_route(self, destination: int, link_metrics: Dict) -> float:
        """
        Evaluate quality of route to destination
        """
        if destination in link_metrics:
            metric = link_metrics[destination]
            if hasattr(metric, 'packet_loss'):
                return 1 - metric.packet_loss
            if hasattr(metric, 'quality'):
                return metric.quality
        return 0.5
        
    def _find_alternative(self, node, swarm: List, link_metrics: Dict) -> Optional[RouteCandidate]:
        """
        Find alternative route to node
        """
        candidates = []
        
        # Find potential alternative paths
        for other in swarm:
            if other.node_id != node.node_id and other.node_id != 0:
                # Check link quality
                if other.node_id in link_metrics:
                    metric = link_metrics[other.node_id]
                    quality = 1 - metric.packet_loss if hasattr(metric, 'packet_loss') else 0.5
                    
                    if quality > self.quality_threshold:
                        # Create candidate route
                        candidate = RouteCandidate(
                            path=[other.node_id, node.node_id],
                            quality=quality,
                            latency=getattr(metric, 'latency', 50),
                            bandwidth=getattr(metric, 'throughput', 50),
                            packet_loss=getattr(metric, 'packet_loss', 0.3),
                            energy_cost=quality * 10,
                            stability=quality * 0.8
                        )
                        candidate.score = self._calculate_route_score(candidate)
                        candidates.append(candidate)
                        
        if candidates:
            # Return best candidate
            candidates.sort(key=lambda x: x.score, reverse=True)
            return candidates[0]
            
        return None
        
    def _calculate_route_score(self, route: RouteCandidate) -> float:
        """
        Calculate score for a route candidate
        """
        score = (
            route.quality * self.weights['quality'] +
            (1 - route.latency / 200) * self.weights['latency'] +
            (route.bandwidth / 100) * self.weights['bandwidth'] +
            (1 - route.packet_loss) * self.weights['packet_loss'] +
            (1 - route.energy_cost / 50) * self.weights['energy'] +
            route.stability * self.weights['stability']
        )
        return max(0, min(1, score))
        
    def _apply_redundant_routing(self, swarm: List):
        """
        Apply redundant routing strategy
        """
        for node in swarm:
            if node.node_id != 0:
                # Keep primary route
                primary = self.routes.get(node.node_id, [])
                
                # Add backup route
                if node.node_id not in self.routes:
                    self.routes[node.node_id] = primary
                    self.route_qualities[node.node_id] = 0.5
                    
    def _apply_fallback_routing(self, swarm: List):
        """
        Apply fallback routing strategy
        """
        for node in swarm:
            if node.node_id != 0:
                # Direct route as fallback
                self.routes[node.node_id] = [node.node_id]
                self.route_qualities[node.node_id] = 0.6
                
    def _generate_optimization_result(self, signal_quality: float, swarm: List) -> Dict:
        """
        Generate optimization result
        """
        result = {
            'status': 'adapted',
            'mode': self.routing_mode.value,
            'signal_quality': signal_quality,
            'route_count': len(self.routes),
            'active_routes': {}
        }
        
        for dest, route in self.routes.items():
            quality = self.route_qualities.get(dest, 0.5)
            result['active_routes'][dest] = {
                'path': route,
                'quality': quality,
                'mode': self.routing_mode.value
            }
            
        return result
    
    def recalculate(self):
        """
        Force route recalculation
        """
        self.routes = {}
        self.route_qualities = {}
        self.last_adaptation = 0
        
    def get_route(self, destination: int) -> Optional[List[int]]:
        """
        Get current route to destination
        """
        return self.routes.get(destination)
        
    def get_route_quality(self, destination: int) -> float:
        """
        Get quality of route to destination
        """
        return self.route_qualities.get(destination, 0.5)
        
    def get_mode(self) -> str:
        """
        Get current routing mode
        """
        return self.routing_mode.value
        
    def get_performance_stats(self) -> Dict:
        """
        Get performance statistics
        """
        return {
            'total_adaptations': self.total_adaptations,
            'successful_adaptations': self.successful_adaptations,
            'route_switches': self.route_switches,
            'current_mode': self.routing_mode.value,
            'active_routes': len(self.routes),
            'history_size': len(self.adaptation_history)
        }
        
    def set_weights(self, weights: Dict):
        """
        Update routing weights
        """
        total = sum(weights.values())
        if total > 0:
            self.weights = {k: v/total for k, v in weights.items()}
            
    def add_route(self, destination: int, path: List[int], quality: float):
        """
        Manually add a route
        """
        self.routes[destination] = path
        self.route_qualities[destination] = quality
        
    def remove_route(self, destination: int):
        """
        Remove a route
        """
        if destination in self.routes:
            del self.routes[destination]
        if destination in self.route_qualities:
            del self.route_qualities[destination]
            
    def get_all_routes(self) -> Dict:
        """
        Get all routes
        """
        return {
            dest: {
                'path': path,
                'quality': self.route_qualities.get(dest, 0.5)
            }
            for dest, path in self.routes.items()
        }
        
    def generate_routing_table(self) -> Dict:
        """
        Generate routing table
        """
        table = {}
        for dest, path in self.routes.items():
            table[dest] = {
                'next_hop': path[0] if path else None,
                'path': path,
                'quality': self.route_qualities.get(dest, 0.5),
                'mode': self.routing_mode.value
            }
        return table


# === DEMONSTRATION ===
def demonstrate_adaptive_routing():
    """
    Demonstrate adaptive routing functionality
    """
    print("=" * 60)
    print("RAVEN-NET Adaptive Routing Demonstration")
    print("=" * 60)
    
    # Initialize adaptive routing
    routing = AdaptiveRouting()
    
    # Create swarm nodes
    class SwarmNode:
        def __init__(self, node_id):
            self.node_id = node_id
            
    swarm = [SwarmNode(0), SwarmNode(1), SwarmNode(2), SwarmNode(3), SwarmNode(4)]
    
    # Create link metrics
    class LinkMetric:
        def __init__(self, packet_loss, latency, throughput):
            self.packet_loss = packet_loss
            self.latency = latency
            self.throughput = throughput
            self.quality = 1 - packet_loss
            
    link_metrics = {
        1: LinkMetric(0.05, 10, 90),
        2: LinkMetric(0.10, 20, 80),
        3: LinkMetric(0.15, 30, 70),
        4: LinkMetric(0.25, 50, 50)
    }
    
    print("\n[1] Testing Different Signal Conditions")
    print("-" * 40)
    
    signal_qualities = [0.8, 0.5, 0.3, 0.15]
    
    for quality in signal_qualities:
        print(f"\n  Signal Quality: {quality:.2f}")
        result = routing.optimize(quality, swarm, link_metrics)
        print(f"    Mode: {result.get('mode', 'unknown')}")
        print(f"    Routes: {result.get('route_count', 0)}")
        
    print("\n[2] Current Routing State")
    print("-" * 40)
    
    all_routes = routing.get_all_routes()
    for dest, route in all_routes.items():
        print(f"  Destination {dest}: Path {route['path']}, Quality {route['quality']:.3f}")
        
    print("\n[3] Routing Table")
    print("-" * 40)
    
    table = routing.generate_routing_table()
    for dest, entry in table.items():
        print(f"  Destination {dest}: Next Hop {entry['next_hop']}, Mode {entry['mode']}")
        
    print("\n[4] Performance Statistics")
    print("-" * 40)
    
    stats = routing.get_performance_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
        
    print("\n[5] Route Recalculation")
    print("-" * 40)
    
    routing.recalculate()
    print(f"  Routes after recalculation: {len(routing.get_all_routes())}")
    
    print("\n✅ Adaptive Routing Demonstration Complete!")


if __name__ == "__main__":
    demonstrate_adaptive_routing()