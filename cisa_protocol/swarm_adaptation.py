"""
Swarm Adaptation - Coordinates swarm-wide adaptation to interference
"""

import random
import time
from typing import Dict, List


class SwarmAdaptation:
    """
    Manages swarm-wide adaptation strategies
    """
    
    def __init__(self):
        self.adaptation_history = []
        self.current_strategy = {
            'channel': 2.4,
            'power': 20,
            'routing_mode': 'adaptive'
        }
        
    def adapt(self, swarm: List, interference_level: float) -> Dict:
        """
        Determine and execute adaptation strategy
        """
        # Determine strategy based on interference level
        if interference_level > 0.7:
            strategy = self._aggressive_adaptation(swarm)
        elif interference_level > 0.4:
            strategy = self._moderate_adaptation(swarm)
        else:
            strategy = self._normal_operation(swarm)
            
        # Execute strategy
        self._execute_strategy(swarm, strategy)
        
        self.adaptation_history.append({
            'timestamp': time.time(),
            'interference_level': interference_level,
            'strategy': strategy
        })
        
        return strategy
        
    def _aggressive_adaptation(self, swarm: List) -> Dict:
        """
        Aggressive adaptation for high interference
        """
        return {
            'action': 'major_adapt',
            'channel': self._select_optimal_channel(swarm),
            'power': 30,
            'routing': 'redundant',
            'frequency_hop': True,
            'reroute_all': True
        }
        
    def _moderate_adaptation(self, swarm: List) -> Dict:
        """
        Moderate adaptation for medium interference
        """
        return {
            'action': 'minor_adapt',
            'channel': self._select_optimal_channel(swarm),
            'power': 25,
            'routing': 'adaptive',
            'frequency_hop': False,
            'reroute_all': False
        }
        
    def _normal_operation(self, swarm: List) -> Dict:
        """
        Normal operation for low interference
        """
        return {
            'action': 'none',
            'channel': 2.4,
            'power': 20,
            'routing': 'normal',
            'frequency_hop': False,
            'reroute_all': False
        }
        
    def _select_optimal_channel(self, swarm: List) -> float:
        """
        Select optimal channel for swarm
        """
        # Available channels
        channels = [2.4, 2.42, 2.44, 2.46, 2.48]
        
        # In reality, this would use spectrum sensing
        # For simulation, pick a random channel
        return random.choice(channels)
        
    def _execute_strategy(self, swarm: List, strategy: Dict):
        """
        Execute the adaptation strategy on the swarm
        """
        for drone in swarm:
            if strategy['action'] != 'none':
                drone.current_channel = strategy['channel']
                drone.transmission_power = strategy['power']
                
                if strategy.get('reroute_all', False):
                    drone._trigger_reroute()
                    
        print(f"[Swarm Adaptation] Executed: {strategy['action']}")