"""
Path Optimizer - Multi-path Route Optimization
RAVEN-NET Path Optimization Module
"""

import time
import math
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from collections import defaultdict


@dataclass
class PathMetrics:
    """Metrics for a path"""
    path: List[int]
    total_cost: float
    total_latency: float
    total_bandwidth: float
    packet_loss: float
    hop_count: int
    reliability: float
    energy_consumption: float
    diversity_score: float


class PathOptimizer:
    """
    Multi-path route optimization with diversity and redundancy
    """
    
    def __init__(self):
        self.optimized_paths: Dict[int, Dict] = {}
        self.path_cache: Dict[int, List[PathMetrics]] = {}
        self.diversity_cache: Dict[int, float] = {}
        self.optimization_history: List[Dict] = []
        
        # Optimization parameters
        self.max_paths = 5
        self.min_path_diversity = 0.3
        self.max_hops = 10
        self.optimization_window = 5.0  # seconds
        self.last_optimization = 0
        
        # Weights for path scoring
        self.weights = {
            'cost': 0.25,
            'latency': 0.20,
            'bandwidth': 0.15,
            'packet_loss': 0.20,
            'reliability': 0.10,
            'diversity': 0.10
        }
        
        # Performance tracking
        self.total_optimizations = 0
        self.paths_found = 0
        self.paths_rejected = 0
        
    def optimize_paths(self, routing_table: Dict, link_metrics: Dict) -> Dict:
        """
        Optimize paths using multiple criteria
        
        Args:
            routing_table: Current routing table
            link_metrics: Link metrics
            
        Returns:
            Optimized paths
        """
        current_time = time.time()
        
        # Check if optimization needed
        if current_time - self.last_optimization < self.optimization_window:
            return {'status': 'no_optimization_needed'}
            
        optimized = {}
        
        # Process each destination
        for dest_id, entry in routing_table.items():
            paths = self._generate_candidate_paths(dest_id, routing_table, link_metrics)
            
            if paths:
                # Score and select best paths
                scored_paths = self._score_paths(paths, link_metrics)
                
                # Select optimal paths
                selected = self._select_paths(scored_paths)
                
                # Store optimized paths
                optimized[dest_id] = {
                    'primary': selected[0] if selected else None,
                    'alternatives': selected[1:] if len(selected) > 1 else [],
                    'metrics': self._calculate_path_metrics(selected, link_metrics) if selected else {}
                }
                
        self.optimized_paths = optimized
        self.last_optimization = current_time
        self.total_optimizations += 1
        
        self.optimization_history.append({
            'timestamp': current_time,
            'destinations_optimized': len(optimized),
            'total_paths': sum(len(p.get('alternatives', [])) + 1 for p in optimized.values())
        })
        
        return {
            'status': 'optimized',
            'paths': optimized,
            'timestamp': current_time
        }
        
    def _generate_candidate_paths(self, destination: int, routing_table: Dict, link_metrics: Dict) -> List[List[int]]:
        """
        Generate candidate paths to destination
        """
        paths = []
        
        # Get primary path
        if destination in routing_table:
            entry = routing_table[destination]
            if 'path' in entry and entry['path']:
                paths.append(entry['path'])
            elif 'next_hop' in entry:
                paths.append([entry['next_hop']])
                
        # Get alternative paths
        if 'alternatives' in routing_table.get(destination, {}):
            for alt in routing_table[destination]['alternatives']:
                if alt not in paths and len(paths) < self.max_paths:
                    paths.append(alt)
                    
        # Generate synthetic paths if needed
        if len(paths) < self.max_paths:
            synthetic = self._generate_synthetic_paths(destination, routing_table, link_metrics)
            paths.extend(synthetic)
            
        return paths
        
    def _generate_synthetic_paths(self, destination: int, routing_table: Dict, link_metrics: Dict) -> List[List[int]]:
        """
        Generate synthetic alternative paths
        """
        synthetic = []
        
        # Use neighbors to create alternative paths
        for node_id in link_metrics.keys():
            if node_id != destination and node_id != 0:
                if node_id in routing_table:
                    path = routing_table[node_id].get('path', [])
                    if path and path[-1] == destination:
                        if path not in synthetic:
                            synthetic.append(path)
                            
        return synthetic[:self.max_paths - len(synthetic)]
        
    def _score_paths(self, paths: List[List[int]], link_metrics: Dict) -> List[Dict]:
        """
        Score paths based on multiple criteria
        """
        scored_paths = []
        
        for path in paths:
            if not path:
                continue
                
            metrics = self._evaluate_path_metrics(path, link_metrics)
            
            # Calculate weighted score
            score = self._calculate_path_score(metrics)
            
            scored_paths.append({
                'path': path,
                'metrics': metrics,
                'score': score
            })
            
            self.paths_found += 1
            
        # Sort by score
        scored_paths.sort(key=lambda x: x['score'], reverse=True)
        
        return scored_paths
        
    def _evaluate_path_metrics(self, path: List[int], link_metrics: Dict) -> PathMetrics:
        """
        Evaluate comprehensive metrics for a path
        """
        total_cost = 0
        total_latency = 0
        total_bandwidth = float('inf')
        total_packet_loss = 0
        hop_count = len(path)
        reliability = 1.0
        energy_consumption = 0
        
        # Evaluate each hop
        for i in range(len(path) - 1):
            node_id = path[i + 1]
            
            if node_id in link_metrics:
                metric = link_metrics[node_id]
                
                # Get metrics from link
                if hasattr(metric, 'packet_loss'):
                    packet_loss = metric.packet_loss
                    total_packet_loss += packet_loss
                    reliability *= (1 - packet_loss)
                    
                if hasattr(metric, 'latency'):
                    total_latency += metric.latency
                    energy_consumption += metric.latency * 0.1
                    
                if hasattr(metric, 'throughput'):
                    total_bandwidth = min(total_bandwidth, metric.throughput)
                    
                if hasattr(metric, 'quality'):
                    total_cost += 1 - metric.quality
                else:
                    total_cost += 0.5
                    
        # Calculate diversity
        diversity_score = self._calculate_diversity(path)
        
        return PathMetrics(
            path=path,
            total_cost=total_cost,
            total_latency=total_latency,
            total_bandwidth=total_bandwidth if total_bandwidth != float('inf') else 0,
            packet_loss=min(1, total_packet_loss),
            hop_count=hop_count,
            reliability=reliability,
            energy_consumption=energy_consumption,
            diversity_score=diversity_score
        )
        
    def _calculate_path_score(self, metrics: PathMetrics) -> float:
        """
        Calculate weighted score for path
        """
        # Normalize metrics
        cost_score = 1 - min(1, metrics.total_cost / 10)
        latency_score = 1 - min(1, metrics.total_latency / 200)
        bandwidth_score = min(1, metrics.total_bandwidth / 100)
        loss_score = 1 - metrics.packet_loss
        reliability_score = metrics.reliability
        diversity_score = metrics.diversity_score
        
        # Weighted sum
        score = (
            cost_score * self.weights['cost'] +
            latency_score * self.weights['latency'] +
            bandwidth_score * self.weights['bandwidth'] +
            loss_score * self.weights['packet_loss'] +
            reliability_score * self.weights['reliability'] +
            diversity_score * self.weights['diversity']
        )
        
        # Penalties
        if metrics.hop_count > 5:
            score *= 0.8
        if metrics.packet_loss > 0.5:
            score *= 0.7
            
        return max(0, min(1, score))
        
    def _calculate_diversity(self, path: List[int]) -> float:
        """
        Calculate path diversity score
        """
        if len(path) < 2:
            return 1.0
            
        # Check if path is in cache
        path_tuple = tuple(path)
        if path_tuple in self.diversity_cache:
            return self.diversity_cache[path_tuple]
            
        # Calculate diversity based on node distribution
        unique_nodes = len(set(path))
        diversity = unique_nodes / len(path)
        
        # Store in cache
        self.diversity_cache[path_tuple] = diversity
        
        return diversity
        
    def _select_paths(self, scored_paths: List[Dict]) -> List[List[int]]:
        """
        Select optimal set of paths
        """
        if not scored_paths:
            return []
            
        selected = []
        
        # Always select best path
        selected.append(scored_paths[0]['path'])
        
        # Select alternatives with sufficient diversity
        for candidate in scored_paths[1:]:
            if len(selected) >= self.max_paths:
                break
                
            # Check diversity
            is_diverse = True
            for existing in selected:
                diversity = self._calculate_path_diversity(candidate['path'], existing)
                if diversity < self.min_path_diversity:
                    is_diverse = False
                    self.paths_rejected += 1
                    break
                    
            if is_diverse:
                selected.append(candidate['path'])
                
        return selected
        
    def _calculate_path_diversity(self, path1: List[int], path2: List[int]) -> float:
        """
        Calculate diversity between two paths
        """
        set1 = set(path1)
        set2 = set(path2)
        
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        if union == 0:
            return 0
            
        return 1 - (intersection / union)
        
    def _calculate_path_metrics(self, selected_paths: List[List[int]], link_metrics: Dict) -> Dict:
        """
        Calculate aggregate metrics for selected paths
        """
        if not selected_paths:
            return {}
            
        metrics = {
            'total_paths': len(selected_paths),
            'average_score': 0,
            'redundancy': 1.0 if len(selected_paths) > 1 else 0.5,
            'diversity': 0,
            'total_latency': 0,
            'total_bandwidth': 0,
            'total_packet_loss': 0
        }
        
        scores = []
        for path in selected_paths:
            path_metrics = self._evaluate_path_metrics(path, link_metrics)
            score = self._calculate_path_score(path_metrics)
            scores.append(score)
            
            metrics['total_latency'] += path_metrics.total_latency
            metrics['total_bandwidth'] += path_metrics.total_bandwidth
            metrics['total_packet_loss'] += path_metrics.packet_loss
            
        metrics['average_score'] = sum(scores) / len(scores) if scores else 0
        
        # Calculate diversity among paths
        if len(selected_paths) > 1:
            diversities = []
            for i in range(len(selected_paths)):
                for j in range(i + 1, len(selected_paths)):
                    div = self._calculate_path_diversity(selected_paths[i], selected_paths[j])
                    diversities.append(div)
            metrics['diversity'] = sum(diversities) / len(diversities) if diversities else 0
            
        return metrics
        
    def get_optimal_path(self, destination: int) -> Optional[List[int]]:
        """
        Get optimal path for destination
        """
        if destination in self.optimized_paths:
            return self.optimized_paths[destination].get('primary')
        return None
        
    def get_alternative_paths(self, destination: int) -> List[List[int]]:
        """
        Get alternative paths for destination
        """
        if destination in self.optimized_paths:
            return self.optimized_paths[destination].get('alternatives', [])
        return []
        
    def get_all_paths(self, destination: int) -> List[List[int]]:
        """
        Get all paths for destination
        """
        if destination in self.optimized_paths:
            data = self.optimized_paths[destination]
            paths = []
            if data.get('primary'):
                paths.append(data['primary'])
            paths.extend(data.get('alternatives', []))
            return paths
        return []
        
    def get_performance_stats(self) -> Dict:
        """
        Get performance statistics
        """
        return {
            'total_optimizations': self.total_optimizations,
            'paths_found': self.paths_found,
            'paths_rejected': self.paths_rejected,
            'acceptance_rate': self.paths_found / (self.paths_found + self.paths_rejected) if (self.paths_found + self.paths_rejected) > 0 else 0,
            'cache_size': len(self.path_cache),
            'active_destinations': len(self.optimized_paths),
            'history_size': len(self.optimization_history)
        }
        
    def clear_cache(self):
        """
        Clear path cache
        """
        self.path_cache.clear()
        self.diversity_cache.clear()
        
    def reset(self):
        """
        Reset optimizer state
        """
        self.optimized_paths = {}
        self.path_cache = {}
        self.diversity_cache = {}
        self.optimization_history = []
        self.total_optimizations = 0
        self.paths_found = 0
        self.paths_rejected = 0


# === DEMONSTRATION ===
def demonstrate_path_optimizer():
    """
    Demonstrate path optimizer functionality
    """
    print("=" * 60)
    print("RAVEN-NET Path Optimizer Demonstration")
    print("=" * 60)
    
    # Initialize optimizer
    optimizer = PathOptimizer()
    
    # Create link metrics
    class LinkMetric:
        def __init__(self, packet_loss, latency, throughput, quality):
            self.packet_loss = packet_loss
            self.latency = latency
            self.throughput = throughput
            self.quality = quality
            
    link_metrics = {
        1: LinkMetric(0.05, 10, 90, 0.95),
        2: LinkMetric(0.10, 20, 80, 0.90),
        3: LinkMetric(0.15, 30, 70, 0.85),
        4: LinkMetric(0.08, 15, 85, 0.92),
        5: LinkMetric(0.12, 25, 75, 0.88)
    }
    
    # Create routing table
    routing_table = {
        1: {'path': [1], 'alternatives': [[2, 1], [3, 1]]},
        2: {'path': [2], 'alternatives': [[1, 2], [4, 2]]},
        3: {'path': [3], 'alternatives': [[2, 3], [5, 3]]},
        4: {'path': [4], 'alternatives': [[3, 4]]},
        5: {'path': [5], 'alternatives': [[4, 5]]}
    }
    
    print("\n[1] Optimizing Paths")
    print("-" * 40)
    
    result = optimizer.optimize_paths(routing_table, link_metrics)
    print(f"  Status: {result['status']}")
    
    if result['status'] == 'optimized':
        for dest, data in result['paths'].items():
            print(f"\n  Destination {dest}:")
            if data['primary']:
                print(f"    Primary: {data['primary']}")
            if data['alternatives']:
                print(f"    Alternatives: {data['alternatives']}")
                
    print("\n[2] Retrieving Paths")
    print("-" * 40)
    
    for dest in [1, 2, 3]:
        optimal = optimizer.get_optimal_path(dest)
        alternatives = optimizer.get_alternative_paths(dest)
        all_paths = optimizer.get_all_paths(dest)
        
        print(f"\n  Destination {dest}:")
        print(f"    Optimal: {optimal}")
        print(f"    Alternatives: {alternatives}")
        print(f"    All paths: {all_paths}")
        
    print("\n[3] Path Diversity")
    print("-" * 40)
    
    path1 = [1, 2, 3]
    path2 = [1, 4, 3]
    path3 = [1, 5, 3]
    
    div12 = optimizer._calculate_path_diversity(path1, path2)
    div13 = optimizer._calculate_path_diversity(path1, path3)
    div23 = optimizer._calculate_path_diversity(path2, path3)
    
    print(f"  Diversity (path1 vs path2): {div12:.3f}")
    print(f"  Diversity (path1 vs path3): {div13:.3f}")
    print(f"  Diversity (path2 vs path3): {div23:.3f}")
    
    print("\n[4] Performance Statistics")
    print("-" * 40)
    
    stats = optimizer.get_performance_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")
        
    print("\n✅ Path Optimizer Demonstration Complete!")


if __name__ == "__main__":
    demonstrate_path_optimizer()