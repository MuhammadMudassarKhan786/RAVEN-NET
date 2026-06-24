"""
Data Packet Structure for RAVEN-NET Communication
"""

import time
import uuid
from dataclasses import dataclass
from typing import Any, Dict

@dataclass
class Packet:
    """Network packet structure"""
    
    packet_id: str
    source_id: int
    destination_id: int
    packet_type: str  # data, control, heartbeat, cisa
    payload: Any
    timestamp: float
    ttl: int = 10
    priority: int = 1
    
    def __init__(self, source_id: int, destination_id: int, packet_type: str, payload: Any):
        self.packet_id = str(uuid.uuid4())[:8]
        self.source_id = source_id
        self.destination_id = destination_id
        self.packet_type = packet_type
        self.payload = payload
        self.timestamp = time.time()
        self.ttl = 10
        self.priority = 1
        
    def to_dict(self) -> Dict:
        """Convert to dictionary for serialization"""
        return {
            'packet_id': self.packet_id,
            'source_id': self.source_id,
            'destination_id': self.destination_id,
            'packet_type': self.packet_type,
            'payload': self.payload,
            'timestamp': self.timestamp,
            'ttl': self.ttl,
            'priority': self.priority
        }
    
    @classmethod
    def from_dict(cls, data: Dict):
        """Create packet from dictionary"""
        packet = cls(
            source_id=data['source_id'],
            destination_id=data['destination_id'],
            packet_type=data['packet_type'],
            payload=data['payload']
        )
        packet.packet_id = data['packet_id']
        packet.timestamp = data['timestamp']
        packet.ttl = data['ttl']
        packet.priority = data['priority']
        return packet
    
    def is_expired(self) -> bool:
        """Check if packet TTL has expired"""
        return self.ttl <= 0
    
    def decrement_ttl(self):
        """Decrease TTL by 1"""
        self.ttl -= 1
        
    def __repr__(self):
        return f"Packet(id={self.packet_id}, from={self.source_id}, to={self.destination_id}, type={self.packet_type})"