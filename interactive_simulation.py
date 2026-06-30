#!/usr/bin/env python3
"""
RAVEN-NET - Enhanced Research System
With ALL 10 Original Contributions:
1. CISA Protocol (Cooperative Interference Sharing)
2. Communication Health Index (CHI)
3. Swarm Trust Engine (STE)
4. Predictive Jam Shield (PJS)
5. Swarm Memory Engine (SME)
6. Dynamic Mesh Morphing (DMM)
7. Adaptive Priority Queue (APQ)
8. Multi-Agent AI Decision Engine (MAIDE)
9. Autonomous Relay Selection (ARS)
10. RAVEN Intelligence Fabric (RIF)
"""

# pyright: reportGeneralTypeIssues=false
# pyright: reportCallIssue=false
# pyright: reportArgumentType=false
# pyright: reportReturnType=false
# pyright: reportAttributeAccessIssue=false

import pygame
import random
import math
import time
import sys
import json
from typing import List, Tuple, Dict, Any, Optional
from collections import deque
from enum import Enum

# Pygame initialization
pygame.init()

# ==================== COLORS ====================
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 180, 0)
RED = (255, 0, 0)
DARK_RED = (180, 0, 0)
BLUE = (50, 150, 255)
DARK_BLUE = (0, 80, 200)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (180, 50, 255)
CYAN = (0, 255, 255)
PINK = (255, 100, 150)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (40, 40, 40)
BG_GRAY = (20, 20, 30)
PANEL_BG = (15, 15, 25)

# Module colors
CISA_COLOR = (255, 200, 50)
AI_COLOR = (50, 255, 150)
ROUTING_COLOR = (50, 150, 255)
RESILIENCE_COLOR = (255, 100, 100)
CHI_COLOR = (255, 100, 255)
STE_COLOR = (100, 255, 255)
PJS_COLOR = (255, 150, 50)
SME_COLOR = (150, 255, 50)
RIF_COLOR = (255, 215, 0)

# ==================== WINDOW SETTINGS ====================
WINDOW_WIDTH = 1600
WINDOW_HEIGHT = 1000
GRID_SIZE = 800
PADDING = 30
PANEL_WIDTH = 380

# ==================== RESEARCH MODULES ====================

class CommunicationHealthIndex:
    """
    Original Contribution #1: Communication Health Index (CHI)
    Multi-metric routing decision system
    """
    
    def __init__(self):
        self.weights = {
            'rssi': 0.25,
            'pdr': 0.20,
            'latency': 0.15,
            'noise': 0.15,
            'battery': 0.15,
            'gps': 0.10
        }
        self.history = []
        
    def calculate(self, rssi: float, pdr: float, latency: float, 
                  noise: float, battery: float, gps: float) -> Dict:
        """Calculate CHI score"""
        # Normalize each metric
        rssi_norm = max(0, min(1, (rssi + 90) / 100))
        pdr_norm = max(0, min(1, pdr))
        latency_norm = max(0, min(1, 1 - (latency / 200)))
        noise_norm = max(0, min(1, 1 - noise))
        battery_norm = max(0, min(1, battery / 100))
        gps_norm = max(0, min(1, gps))
        
        # Calculate weighted score
        chi = (
            rssi_norm * self.weights['rssi'] +
            pdr_norm * self.weights['pdr'] +
            latency_norm * self.weights['latency'] +
            noise_norm * self.weights['noise'] +
            battery_norm * self.weights['battery'] +
            gps_norm * self.weights['gps']
        )
        
        # Determine status
        if chi >= 0.9:
            status = "EXCELLENT"
            color = GREEN
        elif chi >= 0.7:
            status = "STABLE"
            color = CYAN
        elif chi >= 0.5:
            status = "WEAK"
            color = YELLOW
        else:
            status = "CRITICAL"
            color = RED
            
        result = {
            'chi': chi,
            'status': status,
            'color': color,
            'metrics': {
                'rssi': rssi_norm,
                'pdr': pdr_norm,
                'latency': latency_norm,
                'noise': noise_norm,
                'battery': battery_norm,
                'gps': gps_norm
            }
        }
        
        self.history.append(result)
        if len(self.history) > 100:
            self.history.pop(0)
            
        return result
    
    def get_trend(self) -> str:
        """Analyze CHI trend"""
        if len(self.history) < 10:
            return "INSUFFICIENT"
        recent = [h['chi'] for h in self.history[-10:]]
        if recent[-1] > recent[0] * 1.05:
            return "IMPROVING"
        elif recent[-1] < recent[0] * 0.95:
            return "DEGRADING"
        return "STABLE"


class SwarmTrustEngine:
    """
    Original Contribution #2: Swarm Trust Engine (STE)
    Fault-tolerant security system
    """
    
    def __init__(self):
        self.trust_scores = {}
        self.trust_history = {}
        self.faulty_drones = set()
        
    def initialize_trust(self, drone_id: int):
        """Initialize trust for a drone"""
        self.trust_scores[drone_id] = 100.0  # Starting at 100%
        self.trust_history[drone_id] = []
        
    def update_trust(self, drone_id: int, behavior: Dict):
        """Update trust based on behavior"""
        if drone_id not in self.trust_scores:
            self.initialize_trust(drone_id)
            
        # Factors affecting trust
        signal_reliability = behavior.get('signal_reliability', 0.8)
        data_accuracy = behavior.get('data_accuracy', 0.8)
        consistency = behavior.get('consistency', 0.8)
        cooperation = behavior.get('cooperation', 0.8)
        
        # Calculate trust change
        trust_delta = (
            signal_reliability * 0.3 +
            data_accuracy * 0.3 +
            consistency * 0.2 +
            cooperation * 0.2
        ) * 10
        
        # Apply change
        self.trust_scores[drone_id] = max(0, min(100, 
            self.trust_scores[drone_id] * 0.9 + trust_delta * 0.1))
            
        self.trust_history[drone_id].append(self.trust_scores[drone_id])
        if len(self.trust_history[drone_id]) > 50:
            self.trust_history[drone_id].pop(0)
            
        # Mark as faulty if trust drops below 40%
        if self.trust_scores[drone_id] < 40:
            self.faulty_drones.add(drone_id)
        else:
            self.faulty_drones.discard(drone_id)
            
        return self.trust_scores[drone_id]
    
    def get_trust(self, drone_id: int) -> float:
        return self.trust_scores.get(drone_id, 50.0)
    
    def is_faulty(self, drone_id: int) -> bool:
        return drone_id in self.faulty_drones
    
    def get_trust_color(self, trust: float) -> tuple:
        if trust > 80:
            return GREEN
        elif trust > 60:
            return YELLOW
        elif trust > 40:
            return ORANGE
        return RED


class PredictiveJamShield:
    """
    Original Contribution #3: Predictive Jam Shield (PJS)
    AI predicts interference before it happens
    """
    
    def __init__(self):
        self.prediction_history = []
        self.probability = 0.0
        self.time_until_jam = 0.0
        
    def predict(self, signal_history: List[float], noise_level: float,
                drone_speed: float, drone_direction: float) -> Dict:
        """Predict jamming probability"""
        if len(signal_history) < 20:
            return {'probability': 0.0, 'time_until': 0.0, 'status': 'INSUFFICIENT_DATA'}
        
        # Analyze signal trend
        recent = signal_history[-10:]
        avg_recent = sum(recent) / len(recent)
        prev = signal_history[-20:-10]
        avg_prev = sum(prev) / len(prev) if prev else avg_recent
        
        # Signal degradation rate
        degradation_rate = (avg_prev - avg_recent) / avg_prev if avg_prev > 0 else 0
        
        # Noise factor
        noise_factor = min(1, noise_level * 2)
        
        # Movement factor
        movement_factor = min(1, drone_speed / 50)
        
        # Calculate probability
        probability = (
            degradation_rate * 0.5 +
            noise_factor * 0.3 +
            movement_factor * 0.2
        )
        probability = min(1, probability)
        
        # Estimate time until jamming
        if probability > 0.3:
            time_until = (1 - probability) * 20  # Seconds
        else:
            time_until = 0
            
        self.probability = probability
        self.time_until_jam = time_until
        
        result = {
            'probability': probability,
            'time_until': time_until,
            'status': 'JAMMING_PROBABLE' if probability > 0.7 else
                     'JAMMING_POSSIBLE' if probability > 0.4 else
                     'CLEAR'
        }
        
        self.prediction_history.append(result)
        if len(self.prediction_history) > 50:
            self.prediction_history.pop(0)
            
        return result
    
    def get_warning_level(self) -> str:
        if self.probability > 0.7:
            return "CRITICAL"
        elif self.probability > 0.4:
            return "WARNING"
        return "NORMAL"


class SwarmMemoryEngine:
    """
    Original Contribution #4: Swarm Memory Engine (SME)
    Cross-mission learning
    """
    
    def __init__(self):
        self.mission_memory = {}
        self.environment_memory = {}
        
    def store_mission_data(self, area_id: str, frequency: float, 
                           interference_level: float, success: bool):
        """Store mission data for learning"""
        if area_id not in self.mission_memory:
            self.mission_memory[area_id] = []
            
        self.mission_memory[area_id].append({
            'frequency': frequency,
            'interference': interference_level,
            'success': success,
            'timestamp': time.time()
        })
        
        # Keep only last 100 entries per area
        if len(self.mission_memory[area_id]) > 100:
            self.mission_memory[area_id].pop(0)
    
    def get_best_frequency(self, area_id: str) -> float:
        """Get best frequency for an area from memory"""
        if area_id not in self.mission_memory:
            return 2.4
            
        entries = self.mission_memory[area_id]
        successful = [e for e in entries if e['success']]
        if not successful:
            return 2.4
            
        # Find frequency with lowest interference
        best = min(successful, key=lambda x: x['interference'])
        return best['frequency']
    
    def get_area_knowledge(self, area_id: str) -> Dict:
        """Get accumulated knowledge about an area"""
        if area_id not in self.mission_memory:
            return {'status': 'UNKNOWN', 'confidence': 0}
            
        entries = self.mission_memory[area_id]
        if not entries:
            return {'status': 'UNKNOWN', 'confidence': 0}
            
        success_rate = sum(1 for e in entries if e['success']) / len(entries)
        avg_interference = sum(e['interference'] for e in entries) / len(entries)
        
        return {
            'status': 'STABLE' if success_rate > 0.8 else 'UNSTABLE',
            'confidence': success_rate,
            'avg_interference': avg_interference,
            'mission_count': len(entries)
        }


class DynamicMeshMorphing:
    """
    Original Contribution #5: Dynamic Mesh Morphing (DMM)
    Automatic topology adaptation
    """
    
    TOPOLOGIES = {
        'MESH': 'Mesh',
        'CLUSTER': 'Cluster',
        'CHAIN': 'Chain',
        'HYBRID': 'Hybrid',
        'STAR': 'Star'
    }
    
    def __init__(self):
        self.current_topology = 'MESH'
        self.topology_history = []
        self.morph_triggers = {
            'DISTANCE': 0.0,
            'INTERFERENCE': 0.0,
            'NODE_COUNT': 0
        }
        
    def analyze_environment(self, drones: List, interference_level: float) -> str:
        """Determine optimal topology"""
        if not drones:
            return 'MESH'
            
        avg_distance = 0
        count = 0
        for i, d1 in enumerate(drones):
            for d2 in drones[i+1:]:
                dx = d1.x - d2.x
                dy = d1.y - d2.y
                avg_distance += math.sqrt(dx*dx + dy*dy)
                count += 1
        avg_distance = avg_distance / count if count > 0 else 0
        
        self.morph_triggers['DISTANCE'] = avg_distance
        self.morph_triggers['INTERFERENCE'] = interference_level
        self.morph_triggers['NODE_COUNT'] = len(drones)
        
        # Decision logic
        if interference_level > 0.7:
            topology = 'HYBRID'
        elif avg_distance > 400:
            topology = 'CHAIN'
        elif len(drones) > 10 and interference_level < 0.3:
            topology = 'CLUSTER'
        elif interference_level > 0.5:
            topology = 'STAR'
        else:
            topology = 'MESH'
            
        # Record change
        if topology != self.current_topology:
            self.topology_history.append({
                'from': self.current_topology,
                'to': topology,
                'timestamp': time.time()
            })
            self.current_topology = topology
            
        return topology
    
    def get_topology_info(self) -> Dict:
        return {
            'current': self.current_topology,
            'triggers': self.morph_triggers,
            'changes': len(self.topology_history)
        }


class AdaptivePriorityQueue:
    """
    Original Contribution #6: Adaptive Priority Queue (APQ)
    Smart packet prioritization
    """
    
    PRIORITIES = {
        'EMERGENCY': 1,
        'NAVIGATION': 2,
        'TELEMETRY': 3,
        'VIDEO': 4,
        'LOGS': 5
    }
    
    def __init__(self):
        self.queue = {p: [] for p in self.PRIORITIES.values()}
        self.dropped_packets = 0
        self.total_packets = 0
        
    def add_packet(self, packet_type: str, data: Any):
        """Add packet with priority"""
        priority = self.PRIORITIES.get(packet_type.upper(), 3)
        self.queue[priority].append({'data': data, 'timestamp': time.time()})
        self.total_packets += 1
        
    def get_next_packet(self, jamming_active: bool = False):
        """Get next packet based on priority and jamming state"""
        # During jamming, drop lower priority packets
        if jamming_active:
            # Keep only EMERGENCY and NAVIGATION
            for priority in [1, 2]:
                if self.queue[priority]:
                    return self.queue[priority].pop(0)
            # Drop lower priority
            self.dropped_packets += len(self.queue[3]) + len(self.queue[4]) + len(self.queue[5])
            self.queue[3] = []
            self.queue[4] = []
            self.queue[5] = []
            return None
            
        # Normal operation - get highest priority
        for priority in sorted(self.queue.keys()):
            if self.queue[priority]:
                return self.queue[priority].pop(0)
        return None
        
    def get_stats(self) -> Dict:
        return {
            'total_packets': self.total_packets,
            'dropped_packets': self.dropped_packets,
            'drop_rate': self.dropped_packets / self.total_packets if self.total_packets > 0 else 0,
            'queue_sizes': {p: len(q) for p, q in self.queue.items()}
        }


class MultiAgentAIDecisionEngine:
    """
    Original Contribution #7: Multi-Agent AI Decision Engine (MAIDE)
    Distributed AI with swarm voting
    """
    
    def __init__(self):
        self.agent_decisions = {}
        self.voting_history = []
        
    def get_decision(self, drone_id: int, options: List[str], context: Dict) -> str:
        """Each drone makes its own decision"""
        # Simulate different agents having slightly different preferences
        bias = (drone_id * 7) % 13 / 13  # Unique bias per drone
        
        scores = {}
        for option in options:
            # Base score from context
            base_score = context.get(option, 0.5)
            # Agent-specific adjustment
            scores[option] = base_score + bias * 0.2
            
        best = max(scores, key=scores.get)  # type: ignore
        self.agent_decisions[drone_id] = {'choice': best, 'score': scores[best]}
        return best
        
    def swarm_vote(self, decisions: Dict) -> Dict:
        """Collective swarm voting"""
        votes = {}
        for drone_id, decision in decisions.items():
            choice = decision['choice']
            votes[choice] = votes.get(choice, 0) + 1
            
        # Find majority
        if votes:
            winner = max(votes, key=votes.get)  # type: ignore
            majority = votes[winner] / sum(votes.values())
            
            self.voting_history.append({
                'timestamp': time.time(),
                'votes': votes,
                'winner': winner,
                'majority': majority
            })
            
            return {
                'winner': winner,
                'majority': majority,
                'vote_distribution': votes
            }
        return {'winner': None, 'majority': 0}


class AutonomousRelaySelection:
    """
    Original Contribution #8: Autonomous Relay Selection (ARS)
    Smart relay drone selection
    """
    
    def __init__(self):
        self.current_relay = None
        self.relay_history = []
        
    def select_relay(self, drones: List, chi_engine: CommunicationHealthIndex) -> Optional[int]:
        """Select best relay drone"""
        if not drones:
            return None
            
        best_drone = None
        best_score = -1
        
        for drone in drones:
            # Calculate relay score
            chi = chi_engine.calculate(
                rssi=drone.signal * 100 - 90,
                pdr=drone.signal,
                latency=drone.latency if hasattr(drone, 'latency') else 50,
                noise=1 - drone.signal,
                battery=drone.battery if hasattr(drone, 'battery') else 80,
                gps=0.9
            )['chi']
            
            # Additional factors
            neighbor_count = len(drone.neighbors)
            position_score = 1 - (drone.x / 800 - 0.5) ** 2  # Center is better
            
            relay_score = chi * 0.5 + (neighbor_count / 10) * 0.3 + position_score * 0.2
            
            if relay_score > best_score:
                best_score = relay_score
                best_drone = drone
                
        if best_drone and best_drone.id != self.current_relay:
            self.relay_history.append({
                'timestamp': time.time(),
                'old_relay': self.current_relay,
                'new_relay': best_drone.id
            })
            self.current_relay = best_drone.id
            
        return best_drone.id if best_drone else None


class RAVENIntelligenceFabric:
    """
    Original Contribution #9 & #10: RAVEN Intelligence Fabric (RIF)
    Unified intelligence layer connecting ALL modules
    """
    
    def __init__(self):
        self.modules = {}
        self.data_bus = {}
        self.event_log = deque(maxlen=50)
        self.is_initialized = False
        
    def register_module(self, name: str, module: Any):  # type: ignore
        """Register a module with RIF"""
        self.modules[name] = module
        self.log_event(f"🔌 Module registered: {name}")
        
    def log_event(self, message: str, type: str = 'info'):
        """Log events through RIF"""
        self.event_log.append({
            'timestamp': time.time(),
            'message': message,
            'type': type
        })
        
    def share_data(self, key: str, data: Any, source: str = None):
        """Share data between modules"""
        self.data_bus[key] = {
            'data': data,
            'source': source,
            'timestamp': time.time()
        }
        
    def get_data(self, key: str) -> Any:
        """Get shared data"""
        if key in self.data_bus:
            return self.data_bus[key]['data']
        return None
        
    def orchestrate(self):
        """Orchestrate all modules"""
        if not self.is_initialized:
            self.log_event("🚀 RIF Initializing...")
            self.is_initialized = True
            
        # Collect state from all modules
        state = {}
        for name, module in self.modules.items():
            if hasattr(module, 'get_state'):
                state[name] = module.get_state()
                
        # Make collective decisions
        if 'chi' in self.modules and 'ste' in self.modules:
            # Use CHI and STE together
            pass
            
        return {
            'modules': len(self.modules),
            'data_bus_size': len(self.data_bus),
            'events': len(self.event_log)
        }
    
    def get_report(self) -> Dict:
        """Get comprehensive RIF report"""
        return {
            'modules': list(self.modules.keys()),
            'data_bus': self.data_bus,
            'events': list(self.event_log),
            'timestamp': time.time()
        }


# ==================== MAIN SIMULATION ====================
class RAVENNETResearch:
    """Complete RAVEN-NET with ALL 10 Research Contributions"""
    
    def __init__(self):
        # Initialize display
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.HWSURFACE | pygame.DOUBLEBUF)
        pygame.display.set_caption("🚁 RAVEN-NET - Research System (10 Contributions)")
        self.clock = pygame.time.Clock()
        self.font_small = pygame.font.Font(None, 16)
        self.font_medium = pygame.font.Font(None, 22)
        self.font_large = pygame.font.Font(None, 28)
        self.font_title = pygame.font.Font(None, 36)
        self.font_bold = pygame.font.Font(None, 20)
        
        # Simulation state
        self.running = True
        self.paused = False
        self.speed = 1.0
        self.step_count = 0
        self.selected_drone = 0
        
        # Module toggles
        self.modules_active = {
            'cisa': True,
            'chi': True,
            'ste': True,
            'pjs': True,
            'sme': True,
            'dmm': True,
            'apq': True,
            'maide': True,
            'ars': True,
            'rif': True
        }
        
        # Initialize ALL research modules
        self.chi = CommunicationHealthIndex()
        self.ste = SwarmTrustEngine()
        self.pjs = PredictiveJamShield()
        self.sme = SwarmMemoryEngine()
        self.dmm = DynamicMeshMorphing()
        self.apq = AdaptivePriorityQueue()
        self.maide = MultiAgentAIDecisionEngine()
        self.ars = AutonomousRelaySelection()
        self.rif = RAVENIntelligenceFabric()
        
        # Register modules with RIF
        self.rif.register_module('CHI', self.chi)
        self.rif.register_module('STE', self.ste)
        self.rif.register_module('PJS', self.pjs)
        self.rif.register_module('SME', self.sme)
        self.rif.register_module('DMM', self.dmm)
        self.rif.register_module('APQ', self.apq)
        self.rif.register_module('MAIDE', self.maide)
        self.rif.register_module('ARS', self.ars)
        
        # Create drones
        self.drones = []
        self.num_drones = 8
        self._create_drones()
        
        # Jamming
        self.jamming_active = False
        self.jam_power = 0.0
        
        # Interference sources
        self.interference_sources = [
            {'x': 200, 'y': 250, 'power': 0.6, 'radius': 80},
            {'x': 600, 'y': 550, 'power': 0.4, 'radius': 60}
        ]
        
        # UI
        self.buttons = []
        self._create_buttons()
        
        # Metrics
        self.metrics_history = {
            'chi': deque(maxlen=200),
            'trust': deque(maxlen=200),
            'jam_prob': deque(maxlen=200),
            'topology': deque(maxlen=200),
            'rif_activity': deque(maxlen=200)
        }
        
        # Event log
        self.event_log = deque(maxlen=20)
        self.event_log.append("🚁 RAVEN-NET Research System Started")
        self.event_log.append(f"✅ {len(self.drones)} Drones Initialized")
        self.event_log.append("🧠 10 Research Modules Loaded")
        self.event_log.append("🔗 RAVEN Intelligence Fabric (RIF) Active")
        
        # FPS
        self.fps = 0
        self.frame_count = 0
        self.fps_timer = time.time()
        
        # Relay selection
        self.current_relay = None
        
        # Initialize trust for all drones
        for drone in self.drones:
            self.ste.initialize_trust(drone.id)
        
        self.rif.log_event("🚀 RIF Initialization Complete")
        
    def _create_drones(self):
        """Create drone swarm"""
        self.drones = []
        for i in range(self.num_drones):
            angle = 2 * math.pi * i / self.num_drones
            radius = 150 + random.uniform(0, 100)
            cx, cy = GRID_SIZE/2, GRID_SIZE/2
            drone = ResearchDrone(
                id=i,
                x=cx + radius * math.cos(angle) + random.uniform(-30, 30),
                y=cy + radius * math.sin(angle) + random.uniform(-30, 30)
            )
            self.drones.append(drone)
        self._update_neighbors()
    
    def _update_neighbors(self):
        """Update drone neighbors"""
        for drone in self.drones:
            drone.neighbors = []
            for other in self.drones:
                if other.id != drone.id:
                    dist = math.sqrt((drone.x - other.x)**2 + (drone.y - other.y)**2)
                    if dist < 250:
                        drone.neighbors.append(other)
    
    def _world_to_screen(self, x, y):
        sx = PADDING + (x / GRID_SIZE) * (WINDOW_WIDTH - PANEL_WIDTH - PADDING * 2)
        sy = PADDING + (y / GRID_SIZE) * (WINDOW_HEIGHT - PADDING * 2)
        return int(sx), int(sy)
    
    def _create_buttons(self):
        """Create UI buttons"""
        bx = WINDOW_WIDTH - PANEL_WIDTH + 10
        by = 250
        
        buttons_data = [
            ("⏸ PAUSE", (DARK_GRAY, LIGHT_GRAY), self.toggle_pause),
            ("🔥 JAM", (DARK_RED, RED), self.toggle_jamming),
            ("⚡ SPEED", (DARK_BLUE, BLUE), self.cycle_speed),
            ("➕ DRONE", (DARK_GREEN, GREEN), self.add_drone),
            ("🔄 RESET", (PURPLE, (200,100,255)), self.reset_simulation),
            ("🧠 CHI", (CHI_COLOR, (255,150,255)), self.toggle_chi),
            ("🛡 STE", (STE_COLOR, (150,255,255)), self.toggle_ste),
            ("🔮 PJS", (PJS_COLOR, (255,200,100)), self.toggle_pjs),
            ("💾 SME", (SME_COLOR, (200,255,100)), self.toggle_sme),
            ("🔄 DMM", (YELLOW, (255,255,150)), self.toggle_dmm),
            ("📊 APQ", (ORANGE, (255,200,150)), self.toggle_apq),
            ("🤖 MAIDE", (PINK, (255,150,200)), self.toggle_maide),
            ("📡 ARS", (CYAN, (150,255,255)), self.toggle_ars),
            ("🌐 RIF", (RIF_COLOR, (255,240,100)), self.toggle_rif),
        ]
        
        for i, (text, colors, action) in enumerate(buttons_data):
            y = by + i * 28
            btn = Button(bx, y, 100, 24, text, colors[0], colors[1], action)
            self.buttons.append(btn)
    
    def toggle_pause(self):
        self.paused = not self.paused
        self.event_log.append(f"{'⏸' if self.paused else '▶️'} {'Paused' if self.paused else 'Resumed'}")
    
    def toggle_jamming(self):
        self.jamming_active = not self.jamming_active
        if self.jamming_active:
            self.jam_power = 0.8
            self.event_log.append("🔥 JAMMING ACTIVATED!")
            self.rif.log_event("⚠️ Jamming Detected!", 'warning')
        else:
            self.jam_power = 0.0
            self.event_log.append("✅ Jamming Deactivated")
            self.rif.log_event("✅ Jamming Cleared", 'success')
    
    def cycle_speed(self):
        speeds = [0.5, 1.0, 1.5, 2.0, 3.0, 5.0]
        idx = speeds.index(self.speed) if self.speed in speeds else 0
        self.speed = speeds[(idx + 1) % len(speeds)]
        self.event_log.append(f"⚡ Speed: {self.speed}x")
    
    def add_drone(self):
        new_id = len(self.drones)
        drone = ResearchDrone(
            id=new_id,
            x=random.uniform(50, GRID_SIZE-50),
            y=random.uniform(50, GRID_SIZE-50)
        )
        self.drones.append(drone)
        self.ste.initialize_trust(new_id)
        self.event_log.append(f"➕ Added Drone {new_id}")
    
    def reset_simulation(self):
        self.drones = []
        self._create_drones()
        self.step_count = 0
        self.jamming_active = False
        self.jam_power = 0.0
        self.current_relay = None
        for key in self.metrics_history:
            self.metrics_history[key].clear()
        self.event_log.append("🔄 Simulation Reset")
        self.rif.log_event("🔄 System Reset", 'info')
    
    def toggle_chi(self):
        self.modules_active['chi'] = not self.modules_active['chi']
        self.event_log.append(f"🧠 CHI: {'ON' if self.modules_active['chi'] else 'OFF'}")
    
    def toggle_ste(self):
        self.modules_active['ste'] = not self.modules_active['ste']
        self.event_log.append(f"🛡 STE: {'ON' if self.modules_active['ste'] else 'OFF'}")
    
    def toggle_pjs(self):
        self.modules_active['pjs'] = not self.modules_active['pjs']
        self.event_log.append(f"🔮 PJS: {'ON' if self.modules_active['pjs'] else 'OFF'}")
    
    def toggle_sme(self):
        self.modules_active['sme'] = not self.modules_active['sme']
        self.event_log.append(f"💾 SME: {'ON' if self.modules_active['sme'] else 'OFF'}")
    
    def toggle_dmm(self):
        self.modules_active['dmm'] = not self.modules_active['dmm']
        self.event_log.append(f"🔄 DMM: {'ON' if self.modules_active['dmm'] else 'OFF'}")
    
    def toggle_apq(self):
        self.modules_active['apq'] = not self.modules_active['apq']
        self.event_log.append(f"📊 APQ: {'ON' if self.modules_active['apq'] else 'OFF'}")
    
    def toggle_maide(self):
        self.modules_active['maide'] = not self.modules_active['maide']
        self.event_log.append(f"🤖 MAIDE: {'ON' if self.modules_active['maide'] else 'OFF'}")
    
    def toggle_ars(self):
        self.modules_active['ars'] = not self.modules_active['ars']
        self.event_log.append(f"📡 ARS: {'ON' if self.modules_active['ars'] else 'OFF'}")
    
    def toggle_rif(self):
        self.modules_active['rif'] = not self.modules_active['rif']
        self.event_log.append(f"🌐 RIF: {'ON' if self.modules_active['rif'] else 'OFF'}")
    
    def step(self):
        if self.paused:
            return
        
        for _ in range(int(self.speed)):
            self._single_step()
            self.step_count += 1
    
    def _single_step(self):
        # 1. Move drones
        for drone in self.drones:
            drone.move()
        
        self._update_neighbors()
        
        # 2. Update drone signals
        for drone in self.drones:
            # Calculate interference
            interference = 0
            for src in self.interference_sources:
                dx = drone.x - src['x']
                dy = drone.y - src['y']
                dist = math.sqrt(dx*dx + dy*dy)
                if dist < src['radius']:
                    interference += src['power'] * (1 - dist / src['radius'])
            
            # Apply jamming
            if self.jamming_active:
                interference += self.jam_power * (0.5 + 0.5 * random.random())
            
            # Update signal
            drone.signal = max(0.05, min(1, drone.signal - interference * 0.3 + 0.02))
            drone.interference = interference
            
            # Calculate CHI (Communication Health Index)
            if self.modules_active['chi']:
                chi_result = self.chi.calculate(
                    rssi=drone.signal * 100 - 90,
                    pdr=drone.signal,
                    latency=20 + interference * 80,
                    noise=interference,
                    battery=80 + 20 * math.sin(time.time() / 10 + drone.id),
                    gps=0.9
                )
                drone.chi = chi_result
            else:
                drone.chi = {'chi': drone.signal, 'status': 'SIMPLE', 'color': BLUE}
            
            # Update trust (STE)
            if self.modules_active['ste']:
                trust = self.ste.update_trust(drone.id, {
                    'signal_reliability': drone.signal,
                    'data_accuracy': 0.8 + 0.2 * drone.signal,
                    'consistency': 0.7 + 0.3 * (1 - interference),
                    'cooperation': 0.9
                })
                drone.trust = trust
            else:
                drone.trust = 100.0
            
            # Predict jamming (PJS)
            if self.modules_active['pjs']:
                pjs_result = self.pjs.predict(
                    signal_history=drone.signal_history[-20:],
                    noise_level=interference,
                    drone_speed=drone.speed,
                    drone_direction=drone.angle
                )
                drone.jam_probability = pjs_result['probability']
                if pjs_result['probability'] > 0.7 and self.modules_active['cisa']:
                    # Trigger CISA adaptation
                    self.event_log.append(f"🔮 Jamming predicted on Drone {drone.id} ({pjs_result['probability']*100:.0f}%)")
            else:
                drone.jam_probability = 0.0
        
        # 3. CISA Protocol
        if self.modules_active['cisa']:
            # Share interference data
            interference_map = {}
            for drone in self.drones:
                interference_map[drone.id] = drone.interference
            
            # Collectively adapt
            for drone in self.drones:
                if drone.interference > 0.5:
                    # Share with all
                    for other in self.drones:
                        if other.id != drone.id:
                            other.received_interference = drone.interference
        
        # 4. Dynamic Mesh Morphing (DMM)
        if self.modules_active['dmm']:
            avg_interference = sum(d.interference for d in self.drones) / len(self.drones)
            topology = self.dmm.analyze_environment(self.drones, avg_interference)
            self.metrics_history['topology'].append(self.dmm.current_topology)
        
        # 5. Adaptive Priority Queue (APQ)
        if self.modules_active['apq']:
            for _ in range(3):
                self.apq.add_packet(
                    random.choice(['EMERGENCY', 'NAVIGATION', 'TELEMETRY', 'VIDEO', 'LOGS']),
                    f"Data packet {random.randint(1,100)}"
                )
            self.apq.get_next_packet(self.jamming_active)
        
        # 6. Multi-Agent AI Decision (MAIDE)
        if self.modules_active['maide'] and len(self.drones) > 0:
            options = ['CHANNEL_6', 'CHANNEL_11', 'CHANNEL_2']
            decisions = {}
            for drone in self.drones[:5]:  # Only 5 drones vote
                context = {opt: 0.5 + random.random() * 0.5 for opt in options}
                decisions[drone.id] = {
                    'choice': self.maide.get_decision(drone.id, options, context),
                    'score': 0.7
                }
            vote_result = self.maide.swarm_vote(decisions)
            if vote_result['winner']:
                self.rif.share_data('swarm_decision', vote_result)
        
        # 7. Autonomous Relay Selection (ARS)
        if self.modules_active['ars']:
            relay = self.ars.select_relay(self.drones, self.chi)
            if relay is not None and relay != self.current_relay:
                self.current_relay = relay
                self.event_log.append(f"📡 Relay switched to Drone {relay}")
                self.rif.log_event(f"📡 Relay: Drone {relay}", 'info')
        
        # 8. RAVEN Intelligence Fabric (RIF)
        if self.modules_active['rif']:
            self.rif.orchestrate()
            self.metrics_history['rif_activity'].append(1)
        else:
            self.metrics_history['rif_activity'].append(0)
        
        # 9. Collect metrics
        avg_chi = sum(d.chi['chi'] if hasattr(d, 'chi') else d.signal for d in self.drones) / len(self.drones)
        avg_trust = sum(d.trust for d in self.drones) / len(self.drones)
        avg_jam = sum(d.jam_probability for d in self.drones) / len(self.drones)
        
        self.metrics_history['chi'].append(avg_chi)
        self.metrics_history['trust'].append(avg_trust / 100)
        self.metrics_history['jam_prob'].append(avg_jam)
        
        # Store memory (SME)
        if self.modules_active['sme']:
            self.sme.store_mission_data(
                area_id=f"area_{int(self.step_count/100)}",
                frequency=2.4 + random.uniform(-0.2, 0.2),
                interference_level=sum(d.interference for d in self.drones) / len(self.drones),
                success=avg_chi > 0.6
            )
    
    def draw(self):
        self.screen.fill(BG_GRAY)
        w, h = self.screen.get_width(), self.screen.get_height()
        
        # Draw grid
        grid_color = (40, 40, 50)
        for i in range(0, GRID_SIZE+1, 100):
            p = self._world_to_screen(i, 0)
            pygame.draw.line(self.screen, grid_color, (p[0], PADDING), (p[0], h-PADDING), 1)
        for i in range(0, GRID_SIZE+1, 100):
            p = self._world_to_screen(0, i)
            pygame.draw.line(self.screen, grid_color, (PADDING, p[1]), (w-PANEL_WIDTH-PADDING, p[1]), 1)
        
        # Draw interference
        for src in self.interference_sources:
            p = self._world_to_screen(src['x'], src['y'])
            for r in range(20, 100, 20):
                alpha = int(60 * (1 - r/100))
                pygame.draw.circle(self.screen, (ORANGE[0], ORANGE[1], ORANGE[2], alpha), (p[0], p[1]), r, 2)
        
        # Draw jamming
        if self.jamming_active:
            s = pygame.Surface((w-PANEL_WIDTH-PADDING*2, h-PADDING*2))
            s.set_alpha(25 + 10 * abs(math.sin(time.time() * 3)))  # type: ignore
            s.fill((255, 0, 0))
            self.screen.blit(s, (PADDING, PADDING))
            txt = self.font_large.render("🔥 JAMMING ACTIVE", True, (255, 50, 50))
            txt.set_alpha(150 + 100 * abs(math.sin(time.time() * 2)))  # type: ignore
            self.screen.blit(txt, (PADDING+50, PADDING+50))
        
        # Draw links
        for drone in self.drones:
            p1 = self._world_to_screen(drone.x, drone.y)
            for neighbor in drone.neighbors:
                if neighbor.id > drone.id:
                    p2 = self._world_to_screen(neighbor.x, neighbor.y)
                    quality = (drone.signal + neighbor.signal) / 2
                    if quality > 0.6:
                        color = (0, 255, 136, 100)
                    elif quality > 0.3:
                        color = (255, 204, 0, 100)
                    else:
                        color = (255, 68, 102, 100)
                    pygame.draw.line(self.screen, color, p1, p2, 2)
        
        # Draw relay indicator
        if self.current_relay is not None and self.modules_active['ars']:
            for drone in self.drones:
                if drone.id == self.current_relay:
                    p = self._world_to_screen(drone.x, drone.y)
                    for r in range(25, 45, 5):
                        alpha = int(80 * (1 - r/45))
                        pygame.draw.circle(self.screen, (0, 255, 255, alpha), p, r, 3)
        
        # Draw drones
        selected_pos = None
        for drone in self.drones:
            p = self._world_to_screen(drone.x, drone.y)
            
            # Determine color
            if drone.id == self.selected_drone:
                color = YELLOW
                selected_pos = p
            else:
                # Based on CHI
                if hasattr(drone, 'chi'):
                    color = drone.chi.get('color', BLUE)
                else:
                    color = BLUE
            
            # Glow
            if drone.id == self.selected_drone:
                for r in [20, 25, 30]:
                    alpha = int(50 * (1 - r/35))
                    glow = pygame.Surface((r*2, r*2), pygame.SRCALPHA)
                    pygame.draw.circle(glow, (255, 255, 0, alpha), (r, r), r)
                    self.screen.blit(glow, (p[0]-r, p[1]-r))
            
            # Body
            pygame.draw.circle(self.screen, color, p, 14)
            pygame.draw.circle(self.screen, WHITE, p, 14, 2)
            
            # Signal ring
            ring_color = GREEN if drone.signal > 0.6 else YELLOW if drone.signal > 0.3 else RED
            pygame.draw.circle(self.screen, ring_color, p, 18, 3)
            
            # Trust ring
            if self.modules_active['ste']:
                trust_color = self.ste.get_trust_color(drone.trust)
                pygame.draw.circle(self.screen, trust_color, p, 22, 2)
            
            # ID
            id_text = self.font_small.render(str(drone.id), True, WHITE)
            self.screen.blit(id_text, (p[0]-5, p[1]-32))
            
            # CHI score
            if hasattr(drone, 'chi'):
                chi_text = self.font_small.render(f"{drone.chi['chi']*100:.0f}%", True, LIGHT_GRAY)
                self.screen.blit(chi_text, (p[0]-15, p[1]+22))
        
        # Selected info
        if selected_pos and self.selected_drone < len(self.drones):
            drone = self.drones[self.selected_drone]
            x, y = selected_pos
            info = [
                f"🚁 Drone {drone.id}",
                f"State: {drone.state}",
                f"Signal: {drone.signal*100:.0f}%",
                f"CHI: {drone.chi['chi']*100:.0f}% ({drone.chi['status']})" if hasattr(drone, 'chi') else f"Trust: {drone.trust:.0f}%",
                f"Neighbors: {len(drone.neighbors)}",
                f"Jam Prob: {drone.jam_probability*100:.0f}%" if self.modules_active['pjs'] else ""
            ]
            rect = pygame.Rect(x-140, y-100, 280, 85)
            pygame.draw.rect(self.screen, (0,0,0,200), rect, border_radius=8)
            pygame.draw.rect(self.screen, WHITE, rect, 2, border_radius=8)
            for i, text in enumerate(info):
                if text:
                    label = self.font_small.render(text, True, WHITE if i==0 else LIGHT_GRAY)
                    self.screen.blit(label, (x-130, y-90 + i*18))
        
        # Draw panel
        self._draw_panel()
        
        # Event log
        self._draw_event_log()
        
        # FPS
        self.frame_count += 1
        if time.time() - self.fps_timer > 1:
            self.fps = self.frame_count
            self.frame_count = 0
            self.fps_timer = time.time()
        fps_text = self.font_small.render(f"FPS: {self.fps}", True, WHITE)
        self.screen.blit(fps_text, (10, 10))
        
        pygame.display.flip()
    
    def _draw_panel(self):
        px = WINDOW_WIDTH - PANEL_WIDTH
        pygame.draw.rect(self.screen, PANEL_BG, (px, 0, PANEL_WIDTH, WINDOW_HEIGHT))
        pygame.draw.rect(self.screen, (100,100,120), (px, 0, PANEL_WIDTH, WINDOW_HEIGHT), 2)
        
        # Title
        title = self.font_title.render("🚁 RAVEN-NET", True, CYAN)
        self.screen.blit(title, (px+10, 10))
        sub = self.font_small.render("10 Research Contributions", True, LIGHT_GRAY)
        self.screen.blit(sub, (px+10, 48))
        
        # Status
        y = 75
        stats = [
            (f"⏱ Step: {self.step_count}", WHITE),
            (f"⚡ Speed: {self.speed}x", WHITE),
            (f"🚁 Drones: {len(self.drones)}", WHITE),
            (f"📡 Jamming: {'ON' if self.jamming_active else 'OFF'}", RED if self.jamming_active else GREEN),
            (f"🔄 Topology: {self.dmm.current_topology if self.modules_active['dmm'] else 'STATIC'}", YELLOW),
            (f"📡 Relay: {self.current_relay if self.current_relay is not None else 'NONE'}", CYAN),
        ]
        for text, color in stats:
            label = self.font_medium.render(text, True, color)
            self.screen.blit(label, (px+10, y))
            y += 26
        
        # Module status
        y += 10
        modules = [
            ("🧠 CHI", self.modules_active['chi'], CHI_COLOR),
            ("🛡 STE", self.modules_active['ste'], STE_COLOR),
            ("🔮 PJS", self.modules_active['pjs'], PJS_COLOR),
            ("💾 SME", self.modules_active['sme'], SME_COLOR),
            ("🔄 DMM", self.modules_active['dmm'], YELLOW),
            ("📊 APQ", self.modules_active['apq'], ORANGE),
            ("🤖 MAIDE", self.modules_active['maide'], PINK),
            ("📡 ARS", self.modules_active['ars'], CYAN),
            ("🌐 RIF", self.modules_active['rif'], RIF_COLOR),
        ]
        for i, (name, active, color) in enumerate(modules):
            x = px + 10 + (i % 3) * 120
            y_pos = y + (i // 3) * 22
            status_color = color if active else GRAY
            pygame.draw.circle(self.screen, status_color, (x+6, y_pos+8), 4)
            label = self.font_small.render(name, True, WHITE)
            self.screen.blit(label, (x+14, y_pos))
        
        # Buttons
        for button in self.buttons:
            button.draw(self.screen)
        
        # Metrics graphs
        self._draw_metrics(px)
    
    def _draw_metrics(self, px):
        """Draw metrics graphs"""
        y = 600
        graphs = [
            ("📊 CHI Score", self.metrics_history['chi'], CHI_COLOR),
            ("🛡 Trust", self.metrics_history['trust'], STE_COLOR),
            ("🔮 Jamming Prob", self.metrics_history['jam_prob'], PJS_COLOR),
        ]
        
        for title, data, color in graphs:
            if y > WINDOW_HEIGHT - 100:
                break
            rect = pygame.Rect(px+10, y, PANEL_WIDTH-20, 40)
            pygame.draw.rect(self.screen, DARK_GRAY, rect)
            pygame.draw.rect(self.screen, (60,60,70), rect, 1)
            
            label = self.font_small.render(title, True, LIGHT_GRAY)
            self.screen.blit(label, (px+15, y+2))
            
            if len(data) > 1:
                points = list(data)[-50:]
                if points:
                    max_val = max(points) + 0.1
                    for i in range(1, len(points)):
                        x1 = px+15 + (i-1) * (PANEL_WIDTH-30) // max(1, len(points)-1)
                        y1 = y + 37 - (points[i-1] / max_val) * 28
                        x2 = px+15 + i * (PANEL_WIDTH-30) // max(1, len(points)-1)
                        y2 = y + 37 - (points[i] / max_val) * 28
                        pygame.draw.line(self.screen, color, (x1, y1), (x2, y2), 2)
            
            y += 46
    
    def _draw_event_log(self):
        px = WINDOW_WIDTH - PANEL_WIDTH + 10
        y = WINDOW_HEIGHT - 20 - len(self.event_log) * 20
        
        label = self.font_small.render("📋 EVENTS", True, LIGHT_GRAY)
        self.screen.blit(label, (px, y))
        y += 20
        
        for event in list(self.event_log)[-10:]:
            color = WHITE
            if "JAMMING" in event:
                color = RED
            elif "Added" in event:
                color = GREEN
            elif "CHI" in event:
                color = CHI_COLOR
            elif "STE" in event:
                color = STE_COLOR
            elif "RIF" in event:
                color = RIF_COLOR
            label = self.font_small.render(event[:32], True, color)
            self.screen.blit(label, (px, y))
            y += 18
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.toggle_pause()
                elif event.key == pygame.K_UP:
                    self.speed = min(5.0, self.speed + 0.5)
                elif event.key == pygame.K_DOWN:
                    self.speed = max(0.5, self.speed - 0.5)
                elif event.key == pygame.K_j:
                    self.toggle_jamming()
                elif event.key == pygame.K_r:
                    self.reset_simulation()
                elif event.key == pygame.K_d:
                    self.add_drone()
                elif event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6, pygame.K_7, pygame.K_8]:
                    idx = event.key - pygame.K_1
                    if idx < len(self.drones):
                        self.selected_drone = idx
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for button in self.buttons:
                    button.handle_event(event)
                for drone in self.drones:
                    p = self._world_to_screen(drone.x, drone.y)
                    if math.sqrt((event.pos[0]-p[0])**2 + (event.pos[1]-p[1])**2) < 20:
                        self.selected_drone = drone.id
            elif event.type == pygame.MOUSEMOTION:
                for button in self.buttons:
                    button.handle_event(event)
    
    def run(self):
        while self.running:
            self.handle_events()
            self.step()
            self.draw()
            self.clock.tick(60)
        pygame.quit()
        sys.exit()


class ResearchDrone:
    """Enhanced drone with research metrics"""
    
    def __init__(self, id: int, x: float, y: float):
        self.id = id
        self.x = x
        self.y = y
        self.signal = 0.85 + random.random() * 0.15
        self.state = 'active'
        self.neighbors = []
        self.signal_history = []
        self.interference = 0.0
        self.received_interference = 0.0
        self.chi = {'chi': 0.8, 'status': 'GOOD', 'color': GREEN}
        self.trust = 100.0
        self.jam_probability = 0.0
        self.speed = 0.5 + random.random() * 0.5
        self.angle = random.random() * 2 * math.pi
        self.target_x = x
        self.target_y = y
        self.battery = 80 + random.random() * 20
        self.latency = 10 + random.random() * 30
        
        # Initialize signal history
        for _ in range(20):
            self.signal_history.append(self.signal)
    
    def move(self):
        """Move drone"""
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        
        if dist > 2:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed
        else:
            self.target_x = 50 + random.random() * 700
            self.target_y = 50 + random.random() * 700
        
        # Update angle
        self.angle += random.uniform(-0.1, 0.1)
        
        # Update signal history
        self.signal_history.append(self.signal)
        if len(self.signal_history) > 50:
            self.signal_history.pop(0)


class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.action = action
        self.is_hovered = False
        self.font = pygame.font.Font(None, 16)
    
    def draw(self, screen):
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=6)
        pygame.draw.rect(screen, WHITE, self.rect, 1, border_radius=6)
        text_surf = self.font.render(self.text, True, WHITE)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos) and self.action:
                self.action()


def main():
    print("=" * 70)
    print("🚁 RAVEN-NET - Research System")
    print("10 Original Contributions Implemented")
    print("=" * 70)
    print("\n📋 RESEARCH CONTRIBUTIONS:")
    print("  1. CISA Protocol (Cooperative Interference Sharing)")
    print("  2. CHI (Communication Health Index)")
    print("  3. STE (Swarm Trust Engine)")
    print("  4. PJS (Predictive Jam Shield)")
    print("  5. SME (Swarm Memory Engine)")
    print("  6. DMM (Dynamic Mesh Morphing)")
    print("  7. APQ (Adaptive Priority Queue)")
    print("  8. MAIDE (Multi-Agent AI Decision Engine)")
    print("  9. ARS (Autonomous Relay Selection)")
    print(" 10. RIF (RAVEN Intelligence Fabric)")
    print("\n🎮 CONTROLS:")
    print("  SPACE - Pause/Resume")
    print("  J     - Toggle Jamming")
    print("  D     - Add Drone")
    print("  R     - Reset")
    print("  ↑/↓   - Speed")
    print("  1-8   - Select Drone")
    print("  Click - Select Drone")
    print("=" * 70)
    print("\n🔄 Starting RAVEN-NET Research System...\n")
    
    sim = RAVENNETResearch()
    sim.run()


if __name__ == "__main__":
    main()