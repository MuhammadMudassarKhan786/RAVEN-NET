"""
Channel Optimizer - Selects optimal communication channels
"""

import random
import time
import numpy as np
from typing import List, Dict


class ChannelOptimizer:
    """
    Optimizes frequency channel selection
    """
    
    def __init__(self):
        self.available_channels = [2.4, 2.42, 2.44, 2.46, 2.48]
        self.channel_quality = {ch: 1.0 for ch in self.available_channels}
        self.history = []
        
    def select_best_channel(self, channels: List[float] = None) -> float:
        """
        Select the best available channel
        """
        if channels is None:
            channels = self.available_channels
            
        # Simulate channel sensing
        # In reality, would use real measurements
        qualities = {}
        for ch in channels:
            # Simulate varying quality
            base_quality = random.uniform(0.3, 1.0)
            # Add interference patterns
            if random.random() < 0.1:
                base_quality *= 0.5  # Some channels have high interference
            qualities[ch] = base_quality
            
        # Update channel quality map
        for ch, q in qualities.items():
            self.channel_quality[ch] = q
            
        # Select channel with best quality
        best_channel = max(qualities, key=qualities.get)
        
        self.history.append({
            'timestamp': time.time(),
            'selected': best_channel,
            'qualities': qualities
        })
        
        return best_channel
        
    def evaluate_channel(self, channel: float) -> float:
        """
        Evaluate quality of a specific channel
        """
        return self.channel_quality.get(channel, 0.5)
        
    def get_channel_ranking(self) -> List[tuple]:
        """
        Get ranking of channels by quality
        """
        return sorted(self.channel_quality.items(), key=lambda x: x[1], reverse=True)