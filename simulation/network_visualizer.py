"""
Network Visualizer - Visualizes network state
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
from typing import List, Dict


class NetworkVisualizer:
    """
    Visualizes network topology and metrics
    """
    
    def __init__(self):
        self.fig = None
        self.ax = None
        self.figsize = (12, 10)
        
    def visualize_topology(self, swarm: List, title: str = "RAVEN-NET Topology"):
        """
        Visualize drone swarm topology
        """
        self.fig, self.ax = plt.subplots(figsize=self.figsize)
        
        # Plot drones
        for drone in swarm:
            color = self._get_state_color(drone.state.value)
            self.ax.scatter(drone.position[0], drone.position[1], 
                          c=color, s=200, label=f"Node {drone.node_id}")
            self.ax.annotate(f"{drone.node_id}", drone.position[:2], fontsize=10)
            
        # Plot connections
        for drone in swarm:
            for neighbor in drone.neighbors:
                if neighbor.node_id > drone.node_id:  # Avoid double counting
                    self.ax.plot(
                        [drone.position[0], neighbor.position[0]],
                        [drone.position[1], neighbor.position[1]],
                        'gray', alpha=0.5
                    )
                    
        self.ax.set_xlim(0, 1000)
        self.ax.set_ylim(0, 1000)
        self.ax.set_title(title)
        self.ax.set_xlabel("X Position (m)")
        self.ax.set_ylabel("Y Position (m)")
        plt.grid(True, alpha=0.3)
        plt.show()
        
    def visualize_interference(self, interference_field):
        """
        Visualize interference field
        """
        noise_map = interference_field.get_noise_map()
        
        self.fig, self.ax = plt.subplots(figsize=self.figsize)
        im = self.ax.imshow(noise_map, cmap='hot', interpolation='nearest')
        self.ax.set_title("Interference Map")
        self.ax.set_xlabel("X Position")
        self.ax.set_ylabel("Y Position")
        plt.colorbar(im, label="Interference Level")
        plt.show()
        
    def visualize_metrics(self, metrics_history: Dict):
        """
        Visualize metrics over time
        """
        self.fig, axes = plt.subplots(2, 2, figsize=self.figsize)
        
        # Plot packet loss
        if 'packet_loss' in metrics_history:
            axes[0, 0].plot(metrics_history['packet_loss'])
            axes[0, 0].set_title("Packet Loss Over Time")
            axes[0, 0].set_xlabel("Time Step")
            axes[0, 0].set_ylabel("Packet Loss (%)")
            
        # Plot throughput
        if 'throughput' in metrics_history:
            axes[0, 1].plot(metrics_history['throughput'])
            axes[0, 1].set_title("Throughput Over Time")
            axes[0, 1].set_xlabel("Time Step")
            axes[0, 1].set_ylabel("Throughput (Mbps)")
            
        # Plot recovery time
        if 'recovery_time' in metrics_history:
            axes[1, 0].hist(metrics_history['recovery_time'], bins=20)
            axes[1, 0].set_title("Recovery Time Distribution")
            axes[1, 0].set_xlabel("Recovery Time (s)")
            axes[1, 0].set_ylabel("Frequency")
            
        # Plot signal quality
        if 'signal_quality' in metrics_history:
            axes[1, 1].plot(metrics_history['signal_quality'])
            axes[1, 1].set_title("Signal Quality Over Time")
            axes[1, 1].set_xlabel("Time Step")
            axes[1, 1].set_ylabel("Signal Quality")
            
        plt.tight_layout()
        plt.show()
        
    def _get_state_color(self, state: str) -> str:
        """Get color based on state"""
        colors = {
            'active': 'green',
            'degraded': 'orange',
            'lost': 'red',
            'fallback': 'blue',
            'recovering': 'yellow',
            'idle': 'gray'
        }
        return colors.get(state, 'gray')
        
    def visualize_timeline(self, events: List):
        """
        Visualize timeline of events
        """
        self.fig, self.ax = plt.subplots(figsize=self.figsize)
        
        for i, event in enumerate(events):
            color = self._get_event_color(event['type'])
            self.ax.barh(i, event['duration'], left=event['start'],
                        height=0.5, color=color, alpha=0.8)
            self.ax.text(event['start'] + event['duration']/2, i,
                        event['label'], ha='center', va='center')
                        
        self.ax.set_xlabel("Time")
        self.ax.set_ylabel("Event")
        self.ax.set_title("Timeline of Events")
        plt.tight_layout()
        plt.show()
        
    def _get_event_color(self, event_type: str) -> str:
        """Get color based on event type"""
        colors = {
            'normal': 'green',
            'interference': 'orange',
            'jamming': 'red',
            'recovery': 'blue',
            'fallback': 'purple'
        }
        return colors.get(event_type, 'gray')