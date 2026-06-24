"""
Mesh Network Topology Management
"""

import networkx as nx
import random
import math
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from .drone_node import DroneNode


class MeshNetwork:
    """
    Manages mesh network topology and connectivity
    """
    
    def __init__(self):
        self.graph = nx.Graph()
        self.nodes = {}
        self.node_positions = {}
        self.edge_weights = {}
        self.adjacency_matrix = None
        
    def add_node(self, drone: DroneNode):
        """Add a drone to the mesh network"""
        self.nodes[drone.node_id] = drone
        self.node_positions[drone.node_id] = drone.position
        self.graph.add_node(drone.node_id, pos=drone.position)
        
    def add_edge(self, node1_id: int, node2_id: int, weight: float = 1.0):
        """Add an edge between two nodes"""
        if node1_id in self.nodes and node2_id in self.nodes:
            self.graph.add_edge(node1_id, node2_id, weight=weight)
            self.edge_weights[(node1_id, node2_id)] = weight
            self.edge_weights[(node2_id, node1_id)] = weight
            
    def build_topology(self, swarm: List[DroneNode], max_distance: float = 300):
        """
        Build mesh topology based on drone positions
        """
        self.graph.clear()
        
        # Add all nodes
        for drone in swarm:
            self.add_node(drone)
            
        # Add edges based on distance
        for i in range(len(swarm)):
            for j in range(i+1, len(swarm)):
                distance = self._calculate_distance(swarm[i].position, swarm[j].position)
                if distance <= max_distance:
                    weight = distance / max_distance
                    self.add_edge(swarm[i].node_id, swarm[j].node_id, weight)
                    
        # Calculate adjacency matrix
        self._calculate_adjacency_matrix()
        
    def _calculate_distance(self, pos1: Tuple, pos2: Tuple) -> float:
        """Calculate Euclidean distance"""
        dx = pos1[0] - pos2[0]
        dy = pos1[1] - pos2[1]
        dz = pos1[2] - pos2[2]
        return math.sqrt(dx*dx + dy*dy + dz*dz)
    
    def _calculate_adjacency_matrix(self):
        """Calculate adjacency matrix"""
        n = len(self.nodes)
        self.adjacency_matrix = [[0] * n for _ in range(n)]
        
        for i, node1 in enumerate(self.nodes.keys()):
            for j, node2 in enumerate(self.nodes.keys()):
                if self.graph.has_edge(node1, node2):
                    self.adjacency_matrix[i][j] = 1
                    
    def find_path(self, source_id: int, destination_id: int) -> List[int]:
        """
        Find shortest path between two nodes
        """
        try:
            path = nx.shortest_path(self.graph, source_id, destination_id, weight='weight')
            return path
        except nx.NetworkXNoPath:
            return []
            
    def find_all_paths(self, source_id: int, destination_id: int) -> List[List[int]]:
        """
        Find all paths between two nodes
        """
        try:
            paths = list(nx.all_simple_paths(self.graph, source_id, destination_id))
            return paths
        except nx.NetworkXNoPath:
            return []
            
    def get_neighbors(self, node_id: int) -> List[int]:
        """
        Get neighbors of a node
        """
        if node_id in self.graph:
            return list(self.graph.neighbors(node_id))
        return []
        
    def get_degree(self, node_id: int) -> int:
        """Get degree of a node"""
        return self.graph.degree(node_id)
    
    def calculate_connectivity(self) -> float:
        """
        Calculate network connectivity (1 = fully connected)
        """
        if len(self.nodes) <= 1:
            return 1.0
            
        try:
            is_connected = nx.is_connected(self.graph)
            return 1.0 if is_connected else 0.0
        except:
            return 0.0
            
    def get_network_stats(self) -> Dict:
        """
        Get network statistics
        """
        return {
            'num_nodes': len(self.nodes),
            'num_edges': self.graph.number_of_edges(),
            'connectivity': self.calculate_connectivity(),
            'density': nx.density(self.graph),
            'average_degree': sum(dict(self.graph.degree()).values()) / len(self.nodes) if len(self.nodes) > 0 else 0,
            'diameter': nx.diameter(self.graph) if nx.is_connected(self.graph) else float('inf'),
            'clustering_coefficient': nx.average_clustering(self.graph)
        }
        
    def visualize(self, show_labels: bool = True):
        """
        Visualize the mesh network
        """
        import matplotlib.pyplot as plt
        
        pos = nx.get_node_attributes(self.graph, 'pos')
        pos_2d = {node: (pos[node][0], pos[node][1]) for node in pos}
        
        plt.figure(figsize=(10, 8))
        nx.draw(self.graph, pos_2d, with_labels=show_labels, 
                node_color='lightblue', node_size=500, 
                edge_color='gray', font_size=10, font_weight='bold')
        plt.title('RAVEN-NET Mesh Topology')
        plt.show()