"""
Interference Sharing - Enables swarm-wide sharing of interference intelligence
"""

import time
from typing import Dict, List, Any


class InterferenceSharing:
    """
    Handles sharing of interference data across swarm
    """
    
    def __init__(self):
        self.shared_data = {}  # source_id -> data
        self.sharing_history = []
        self.last_share_time = 0
        
    def broadcast(self, source_drone, swarm: List, data: Dict):
        """
        Broadcast interference data to all swarm members
        """
        data['source_id'] = source_drone.node_id
        data['timestamp'] = time.time()
        
        for drone in swarm:
            if drone.node_id != source_drone.node_id:
                drone.receive_interference_report(source_drone.node_id, data)
                
        self.shared_data[source_drone.node_id] = data
        self.sharing_history.append({
            'source': source_drone.node_id,
            'data': data,
            'timestamp': time.time()
        })
        
        print(f"[CISA] Node {source_drone.node_id} shared interference data: {data['level']:.2f}")
        
    def receive_report(self, source_id: int, report: Dict):
        """
        Receive interference report from another node
        """
        self.shared_data[source_id] = report
        self.sharing_history.append({
            'source': source_id,
            'data': report,
            'timestamp': time.time()
        })
        
    def get_shared_data(self, source_id: int) -> Dict:
        """
        Get shared data from a specific source
        """
        return self.shared_data.get(source_id, {})
        
    def get_all_shared_data(self) -> Dict:
        """
        Get all shared data
        """
        return self.shared_data
        
    def get_swarm_interference_map(self) -> Dict:
        """
        Generate a map of interference across the swarm
        """
        interference_map = {}
        for source_id, data in self.shared_data.items():
            interference_map[source_id] = {
                'level': data.get('level', 0),
                'position': data.get('position', (0, 0, 0)),
                'timestamp': data.get('timestamp', 0)
            }
        return interference_map
        
    def get_average_interference(self) -> float:
        """
        Calculate average interference across swarm
        """
        if not self.shared_data:
            return 0
        levels = [data.get('level', 0) for data in self.shared_data.values()]
        return sum(levels) / len(levels)