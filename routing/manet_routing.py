"""
MANET Routing - Mobile Ad-hoc Network Routing Protocol
RAVEN-NET MANET Routing Implementation
"""

import time
import math
import random
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from collections import defaultdict


@dataclass
class RouteEntry:
    """Routing table entry"""
    destination: int
    next_hop: int
    hop_count: int
    sequence_number: int
    quality_score: float
    timestamp: float
    is_active: bool = True
    path: List[int] = None


@dataclass
class RouteRequest:
    """Route request packet"""
    source_id: int
    destination_id: int
    request_id: int
    hop_count: int
    path: List[int]
    timestamp: float


class MANETRouting:
    """
    MANET Routing Protocol Implementation
    Supports AODV-like routing with enhancements
    """
    
    def __init__(self):
        self.routing_table: Dict[int, RouteEntry] = {}
        self.route_requests: Dict[int, RouteRequest] = {}
        self.route_replies: Dict[int, RouteEntry] = {}
        self.request_id_counter = 0
        
        # Routing parameters
        self.max_hops = 20
        self.route_timeout = 30.0  # seconds
        self.active_route_timeout = 10.0
        self.hello_interval = 1.0
        
        # Neighbor management
        self.neighbors: Dict[int, Dict] = {}
        self.neighbor_timeout = 5.0
        
        # Performance metrics
        self.routes_created = 0
        self.routes_expired = 0
        self.route_discoveries = 0
        self.route_repairs = 0
        
        # Network state
        self.node_id = None
        self.last_hello = 0
        self.is_initialized = False
        
    def initialize(self, node_id: int):
        """
        Initialize routing for a node
        """
        self.node_id = node_id
        self.is_initialized = True
        self.routing_table = {}
        self.neighbors = {}
        self.last_hello = time.time()
        
        # Add self route
        self.routing_table[node_id] = RouteEntry(
            destination=node_id,
            next_hop=node_id,
            hop_count=0,
            sequence_number=0,
            quality_score=1.0,
            timestamp=time.time(),
            path=[node_id]
        )
        
        return {'status': 'initialized', 'node_id': node_id}
    
    def build_table(self, node_id: int, neighbors: List, link_metrics: Dict) -> Dict:
        """
        Build routing table from neighbor information
        
        Args:
            node_id: Current node ID
            neighbors: List of neighbor nodes
            link_metrics: Link quality metrics
            
        Returns:
            Routing table dictionary
        """
        self.node_id = node_id
        self.is_initialized = True
        
        # Update neighbor list
        self._update_neighbors(neighbors, link_metrics)
        
        # Build routes to neighbors
        for neighbor in neighbors:
            neighbor_id = neighbor.node_id
            
            # Get link quality
            quality = 1.0
            if neighbor_id in link_metrics:
                metric = link_metrics[neighbor_id]
                if hasattr(metric, 'packet_loss'):
                    quality = 1 - metric.packet_loss
                elif hasattr(metric, 'quality'):
                    quality = metric.quality
                    
            # Create route entry
            self.routing_table[neighbor_id] = RouteEntry(
                destination=neighbor_id,
                next_hop=neighbor_id,
                hop_count=1,
                sequence_number=1,
                quality_score=quality,
                timestamp=time.time(),
                path=[node_id, neighbor_id]
            )
            
            self.routes_created += 1
            
        # Discover routes to other nodes if needed
        # (Simplified for simulation)
        
        # Convert to dictionary format for return
        routing_dict = {}
        for dest, entry in self.routing_table.items():
            if dest != node_id:
                routing_dict[dest] = {
                    'next_hop': entry.next_hop,
                    'hops': entry.hop_count,
                    'quality': entry.quality_score,
                    'path': entry.path if entry.path else [node_id, entry.next_hop],
                    'timestamp': entry.timestamp
                }
                
        return routing_dict
    
    def _update_neighbors(self, neighbors: List, link_metrics: Dict):
        """
        Update neighbor list with current information
        """
        current_time = time.time()
        neighbor_ids = [n.node_id for n in neighbors]
        
        # Add/update neighbors
        for neighbor in neighbors:
            neighbor_id = neighbor.node_id
            quality = 1.0
            
            if neighbor_id in link_metrics:
                metric = link_metrics[neighbor_id]
                if hasattr(metric, 'packet_loss'):
                    quality = 1 - metric.packet_loss
                elif hasattr(metric, 'quality'):
                    quality = metric.quality
                    
            self.neighbors[neighbor_id] = {
                'last_seen': current_time,
                'quality': quality,
                'position': neighbor.position if hasattr(neighbor, 'position') else None
            }
            
        # Remove expired neighbors
        expired = []
        for nid, data in self.neighbors.items():
            if current_time - data['last_seen'] > self.neighbor_timeout:
                expired.append(nid)
                
        for nid in expired:
            del self.neighbors[nid]
            if nid in self.routing_table:
                self.routing_table[nid].is_active = False
                self.routes_expired += 1
                
    def discover_route(self, destination_id: int) -> Optional[List[int]]:
        """
        Discover route to destination using route discovery
        """
        if not self.is_initialized:
            return None
            
        self.route_discoveries += 1
        self.request_id_counter += 1
        
        # Check if route already exists
        if destination_id in self.routing_table:
            entry = self.routing_table[destination_id]
            if entry.is_active and time.time() - entry.timestamp < self.active_route_timeout:
                return entry.path if entry.path else [self.node_id, entry.next_hop]
                
        # Create route request
        request = RouteRequest(
            source_id=self.node_id,
            destination_id=destination_id,
            request_id=self.request_id_counter,
            hop_count=0,
            path=[self.node_id],
            timestamp=time.time()
        )
        
        self.route_requests[request.request_id] = request
        
        # Simulate route discovery (broadcast to neighbors)
        # In simulation, just create direct route
        if destination_id in self.neighbors:
            # Direct neighbor
            self.routing_table[destination_id] = RouteEntry(
                destination=destination_id,
                next_hop=destination_id,
                hop_count=1,
                sequence_number=1,
                quality_score=self.neighbors[destination_id]['quality'],
                timestamp=time.time(),
                path=[self.node_id, destination_id]
            )
            return [self.node_id, destination_id]
            
        # Try to find through neighbor
        # In real implementation, this would flood the network
        # For simulation, we'll create a simple multi-hop path
        if len(self.neighbors) > 0:
            # Pick best neighbor
            best_neighbor = max(self.neighbors.items(), key=lambda x: x[1]['quality'])
            if best_neighbor[1]['quality'] > 0.3:
                self.routing_table[destination_id] = RouteEntry(
                    destination=destination_id,
                    next_hop=best_neighbor[0],
                    hop_count=2,
                    sequence_number=1,
                    quality_score=best_neighbor[1]['quality'] * 0.8,
                    timestamp=time.time(),
                    path=[self.node_id, best_neighbor[0], destination_id]
                )
                return [self.node_id, best_neighbor[0], destination_id]
                
        return None
        
    def update_routes(self, new_metrics: Dict):
        """
        Update routing table with new metrics
        """
        current_time = time.time()
        
        for dest_id, metric in new_metrics.items():
            if dest_id in self.routing_table:
                entry = self.routing_table[dest_id]
                
                # Update quality
                if hasattr(metric, 'packet_loss'):
                    new_quality = 1 - metric.packet_loss
                    entry.quality_score = (entry.quality_score + new_quality) / 2
                    
                entry.timestamp = current_time
                
    def get_next_hop(self, destination_id: int) -> Optional[int]:
        """
        Get next hop for a destination
        """
        if destination_id in self.routing_table:
            entry = self.routing_table[destination_id]
            if entry.is_active:
                return entry.next_hop
        return None
        
    def get_route_quality(self, destination_id: int) -> float:
        """
        Get quality of route to destination
        """
        if destination_id in self.routing_table:
            return self.routing_table[destination_id].quality_score
        return 0.0
        
    def repair_route(self, destination_id: int) -> bool:
        """
        Attempt to repair a broken route
        """
        self.route_repairs += 1
        
        if destination_id not in self.routing_table:
            return False
            
        entry = self.routing_table[destination_id]
        
        # Try to find alternative path
        alternative = self.discover_route(destination_id)
        
        if alternative:
            # Update route
            entry.path = alternative
            entry.next_hop = alternative[1] if len(alternative) > 1 else destination_id
            entry.timestamp = time.time()
            entry.is_active = True
            return True
            
        return False
        
    def cleanup_expired_routes(self):
        """
        Remove expired routes from routing table
        """
        current_time = time.time()
        expired = []
        
        for dest, entry in self.routing_table.items():
            if dest != self.node_id and current_time - entry.timestamp > self.route_timeout:
                expired.append(dest)
                
        for dest in expired:
            del self.routing_table[dest]
            self.routes_expired += 1
            
        return len(expired)
        
    def get_routing_table_summary(self) -> Dict:
        """
        Get summary of routing table
        """
        return {
            'total_routes': len(self.routing_table),
            'active_routes': sum(1 for e in self.routing_table.values() if e.is_active),
            'routes_created': self.routes_created,
            'routes_expired': self.routes_expired,
            'route_discoveries': self.route_discoveries,
            'route_repairs': self.route_repairs,
            'neighbors': len(self.neighbors),
            'timestamp': time.time()
        }
        
    def get_route_path(self, destination_id: int) -> Optional[List[int]]:
        """
        Get full path to destination
        """
        if destination_id in self.routing_table:
            entry = self.routing_table[destination_id]
            if entry.path:
                return entry.path
            elif entry.next_hop:
                return [self.node_id, entry.next_hop]
        return None
        
    def route_exists(self, destination_id: int) -> bool:
        """
        Check if route exists to destination
        """
        return destination_id in self.routing_table and self.routing_table[destination_id].is_active
        
    def send_hello(self):
        """
        Send hello message to neighbors
        """
        self.last_hello = time.time()
        # In simulation, this would broadcast to neighbors
        return {'type': 'hello', 'source': self.node_id, 'timestamp': self.last_hello}
        
    def process_route_request(self, request: RouteRequest) -> Dict:
        """
        Process incoming route request
        """
        # Check if we've seen this request
        if request.request_id in self.route_requests:
            return {'status': 'duplicate', 'request_id': request.request_id}
            
        self.route_requests[request.request_id] = request
        
        # Check if we are the destination
        if request.destination_id == self.node_id:
            # Generate route reply
            return {
                'status': 'reply',
                'source_id': request.source_id,
                'destination_id': self.node_id,
                'path': request.path + [self.node_id],
                'timestamp': time.time()
            }
            
        # Forward request
        request.hop_count += 1
        request.path.append(self.node_id)
        
        if request.hop_count < self.max_hops:
            return {
                'status': 'forward',
                'request': request
            }
            
        return {'status': 'expired', 'request_id': request.request_id}
        
    def process_route_reply(self, reply: Dict) -> bool:
        """
        Process incoming route reply
        """
        destination = reply['source_id']
        path = reply['path']
        
        if len(path) > 1:
            next_hop = path[1]  # Next hop from current node
            quality = 0.8  # Default quality
            
            self.routing_table[destination] = RouteEntry(
                destination=destination,
                next_hop=next_hop,
                hop_count=len(path) - 1,
                sequence_number=1,
                quality_score=quality,
                timestamp=time.time(),
                path=path
            )
            
            self.routes_created += 1
            return True
            
        return False


# === DEMONSTRATION ===
def demonstrate_manet_routing():
    """
    Demonstrate MANET routing functionality
    """
    print("=" * 60)
    print("RAVEN-NET MANET Routing Demonstration")
    print("=" * 60)
    
    # Create routing instance
    routing = MANETRouting()
    
    # Initialize for node 0
    routing.initialize(0)
    
    print("\n[1] Initializing MANET Routing")
    print("-" * 40)
    print(f"  Node ID: {routing.node_id}")
    print(f"  Initialized: {routing.is_initialized}")
    
    # Create some neighbor nodes
    class NeighborNode:
        def __init__(self, node_id):
            self.node_id = node_id
            self.position = (0, 0, 0)
            
    neighbors = [
        NeighborNode(1),
        NeighborNode(2),
        NeighborNode(3)
    ]
    
    # Create link metrics
    class LinkMetric:
        def __init__(self, packet_loss):
            self.packet_loss = packet_loss
            
    link_metrics = {
        1: LinkMetric(0.05),
        2: LinkMetric(0.10),
        3: LinkMetric(0.15)
    }
    
    print("\n[2] Building Routing Table")
    print("-" * 40)
    routing_table = routing.build_table(0, neighbors, link_metrics)
    
    print(f"  Routes created: {routing.routes_created}")
    print(f"  Routing table size: {len(routing_table)}")
    
    for dest, entry in routing_table.items():
        print(f"    Destination {dest}: Next Hop {entry['next_hop']}, Quality {entry['quality']:.3f}")
        
    print("\n[3] Route Discovery")
    print("-" * 40)
    
    # Discover route to node 3
    path = routing.discover_route(3)
    print(f"  Discovered path to 3: {path}")
    
    # Discover route to node 5 (not in network)
    path = routing.discover_route(5)
    print(f"  Discovered path to 5: {path} (simulated)")
    
    print("\n[4] Getting Next Hop")
    print("-" * 40)
    
    next_hop = routing.get_next_hop(2)
    print(f"  Next hop to 2: {next_hop}")
    
    quality = routing.get_route_quality(2)
    print(f"  Route quality to 2: {quality:.3f}")
    
    print("\n[5] Route Repair")
    print("-" * 40)
    
    repaired = routing.repair_route(3)
    print(f"  Route repair for 3: {'Success' if repaired else 'Failed'}")
    
    print("\n[6] Routing Table Summary")
    print("-" * 40)
    
    summary = routing.get_routing_table_summary()
    for key, value in summary.items():
        print(f"  {key}: {value}")
        
    print("\n[7] Cleanup Expired Routes")
    print("-" * 40)
    
    expired = routing.cleanup_expired_routes()
    print(f"  Expired routes cleaned: {expired}")
    
    print("\n✅ MANET Routing Demonstration Complete!")


if __name__ == "__main__":
    demonstrate_manet_routing()