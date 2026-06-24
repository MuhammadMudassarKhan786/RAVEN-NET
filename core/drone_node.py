"""
Drone Node Implementation - RAVEN-NET
"""

import random
import time
import math
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from .packet import Packet


class DroneState(Enum):
    """Drone state enum"""
    ACTIVE = "active"
    DEGRADED = "degraded"
    LOST = "lost"
    FALLBACK = "fallback"
    RECOVERING = "recovering"
    IDLE = "idle"


@dataclass
class LinkQuality:
    """Link quality metrics"""
    rssi: float
    snr: float
    packet_loss: float
    latency: float
    throughput: float
    timestamp: float


class DroneNode:
    """RAVEN-NET Drone Node"""
    
    def __init__(self, node_id: int, position: Tuple[float, float, float] = None):
        self.node_id = node_id
        self.position = position if position else (random.uniform(0, 1000), random.uniform(0, 1000), random.uniform(50, 200))
        self.state = DroneState.ACTIVE  # Use enum, not string
        self.transmission_power = 20
        self.current_channel = 2.4
        self.communication_range = 300
        self.routing_table = {}
        self.neighbors = []
        self.link_metrics = {}
        self.signal_history = []
        self.interference_history = []
        self.packets_sent = 0
        self.packets_received = 0
        self.packets_lost = 0
        self.battery = 100.0
        self.last_heartbeat = time.time()
        self.mission_local = False
        self.local_decision_making = False
        
    def sense_environment(self, interference_field) -> Dict:
        """Sense environmental conditions"""
        signal_strength = interference_field.get_signal(self.position)
        interference_level = max(0, min(1, (100 - signal_strength) / 100))
        analysis = {
            'quality': 1 - interference_level,
            'status': 'good' if interference_level < 0.5 else 'poor'
        }
        self.signal_history.append({
            'timestamp': time.time(),
            'signal': signal_strength,
            'interference': interference_level,
            'analysis': analysis
        })
        if len(self.signal_history) > 100:
            self.signal_history = self.signal_history[-100:]
        return {
            'signal_strength': signal_strength,
            'interference_level': interference_level,
            'analysis': analysis
        }
    
    def measure_link_quality(self, target_node) -> LinkQuality:
        """Measure quality of link to another drone"""
        distance = math.sqrt(
            (self.position[0] - target_node.position[0])**2 +
            (self.position[1] - target_node.position[1])**2 +
            (self.position[2] - target_node.position[2])**2
        )
        path_loss = 32.4 + 20 * math.log10(distance + 1) + 20 * math.log10(self.current_channel)
        rssi = self.transmission_power - path_loss + random.gauss(0, 3)
        packet_loss = min(0.95, max(0, (distance / 1000) * 0.5 + random.gauss(0.1, 0.05)))
        return LinkQuality(
            rssi=rssi,
            snr=rssi + 90,
            packet_loss=packet_loss,
            latency=5 + distance * 0.01,
            throughput=100 * (1 - packet_loss),
            timestamp=time.time()
        )
    
    def run_cisa_protocol(self, swarm) -> Dict:
        """Run CISA protocol"""
        if len(self.signal_history) > 0:
            interference = self.signal_history[-1].get('interference', 0)
            if interference > 0.5:
                for drone in swarm:
                    if drone.node_id != self.node_id:
                        drone.receive_interference_report(self.node_id, {
                            'level': interference,
                            'position': self.position
                        })
                return {
                    'interference_data': {'level': interference},
                    'adaptation': {'action': 'adapt'}
                }
        return {}
    
    def receive_interference_report(self, source_id: int, report: Dict):
        """Receive interference report from another drone"""
        pass
    
    def run_ai_analysis(self) -> Dict:
        """Run AI analysis on collected data"""
        if len(self.signal_history) < 10:
            return {'status': 'insufficient_data'}
        recent = self.signal_history[-10:]
        avg_signal = sum(s['signal'] for s in recent) / len(recent)
        return {
            'signal_analysis': {
                'avg_signal': avg_signal,
                'status': 'good' if avg_signal > 50 else 'poor'
            },
            'jamming_prediction': {
                'probability': 0.0 if avg_signal > 40 else 0.8
            }
        }
    
    def update_routing(self, swarm):
        """Update routing table"""
        self.neighbors = []
        for drone in swarm:
            if drone.node_id != self.node_id:
                distance = math.sqrt(
                    (self.position[0] - drone.position[0])**2 +
                    (self.position[1] - drone.position[1])**2 +
                    (self.position[2] - drone.position[2])**2
                )
                if distance <= self.communication_range:
                    self.neighbors.append(drone)
                    self.link_metrics[drone.node_id] = self.measure_link_quality(drone)
    
    def check_resilience(self) -> Dict:
        """Check resilience system"""
        # Check signal health
        if len(self.signal_history) > 0:
            signal = self.signal_history[-1]['signal']
            if signal < 30:
                self.state = DroneState.FALLBACK
                return {'state': 'fallback', 'signal_health': 'poor'}
            elif signal < 50:
                self.state = DroneState.DEGRADED
                return {'state': 'degraded', 'signal_health': 'fair'}
            else:
                self.state = DroneState.ACTIVE
                return {'state': 'active', 'signal_health': 'good'}
        
        # If no signal history, check heartbeat
        if time.time() - self.last_heartbeat > 5.0:
            self.state = DroneState.LOST
            return {'state': 'lost', 'signal_health': 'unknown'}
            
        return {'state': self.state.value, 'signal_health': 'unknown'}
    
    def update_position(self, new_position: Tuple[float, float, float]):
        """Update drone position"""
        self.position = new_position
    
    def get_telemetry(self) -> Dict:
        """Get telemetry data"""
        return {
            'node_id': self.node_id,
            'position': self.position,
            'state': self.state.value,
            'battery': self.battery,
            'transmission_power': self.transmission_power,
            'current_channel': self.current_channel,
            'neighbors': [n.node_id for n in self.neighbors],
            'packets_sent': self.packets_sent,
            'packets_received': self.packets_received,
            'packets_lost': self.packets_lost
        }
    
    def __repr__(self):
        return f"DroneNode(id={self.node_id}, state={self.state.value}, pos={self.position[:2]})"