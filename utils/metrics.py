"""
Metrics Collection and Analysis Module
RAVEN-NET Performance Metrics Tracking
"""

import time
import json
import numpy as np
from typing import List, Dict, Any, Optional
from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class MetricSnapshot:
    """Snapshot of metrics at a point in time"""
    timestamp: float
    packet_loss: float
    throughput: float
    latency: float
    signal_quality: float
    interference_level: float
    connectivity: float
    recovery_time: float
    node_count: int
    active_nodes: int


class Metrics:
    """
    Comprehensive metrics collection and analysis system
    """
    
    def __init__(self):
        self.metrics = {
            'packet_loss': [],
            'throughput': [],
            'latency': [],
            'signal_quality': [],
            'interference_level': [],
            'connectivity': [],
            'recovery_time': [],
            'node_count': [],
            'active_nodes': [],
            'route_changes': [],
            'packets_sent': [],
            'packets_received': [],
            'packets_dropped': []
        }
        
        self.timestamps = []
        self.start_time = time.time()
        self.snapshots: List[MetricSnapshot] = []
        
        # Aggregate statistics
        self.aggregates = {}
        self.history_window = 100
        self.alert_thresholds = {
            'packet_loss': 0.3,
            'latency': 100,
            'connectivity': 0.5,
            'signal_quality': 0.4
        }
        
        # Alert tracking
        self.alerts = []
        self.last_alert_time = 0
        self.alert_cooldown = 5.0  # seconds
        
    def collect(self, swarm: List, link_metrics: Dict = None):
        """
        Collect metrics from swarm
        """
        timestamp = time.time() - self.start_time
        self.timestamps.append(timestamp)
        
        if not swarm:
            return
            
        # Calculate aggregate metrics
        total_packets = sum(d.packets_sent + d.packets_received for d in swarm)
        lost_packets = sum(d.packets_lost for d in swarm)
        
        packet_loss = lost_packets / total_packets if total_packets > 0 else 0
        
        # Signal quality
        qualities = []
        for d in swarm:
            if len(d.signal_history) > 0:
                qual = d.signal_history[-1].get('analysis', {}).get('quality', 0.5)
                qualities.append(qual)
        avg_quality = np.mean(qualities) if qualities else 0.5
        
        # Interference
        interferences = []
        for d in swarm:
            if len(d.signal_history) > 0:
                inter = d.signal_history[-1].get('interference', 0)
                interferences.append(inter)
        avg_interference = np.mean(interferences) if interferences else 0
        
        # Connectivity
        active = sum(1 for d in swarm if d.state.value == 'active')
        connectivity = active / len(swarm) if swarm else 0
        
        # Throughput
        throughput = self._calculate_throughput(swarm)
        
        # Latency
        latency = self._calculate_average_latency(swarm)
        
        # Store metrics
        self.metrics['packet_loss'].append(packet_loss)
        self.metrics['throughput'].append(throughput)
        self.metrics['latency'].append(latency)
        self.metrics['signal_quality'].append(avg_quality)
        self.metrics['interference_level'].append(avg_interference)
        self.metrics['connectivity'].append(connectivity)
        self.metrics['node_count'].append(len(swarm))
        self.metrics['active_nodes'].append(active)
        
        # Store packet stats
        self.metrics['packets_sent'].append(sum(d.packets_sent for d in swarm))
        self.metrics['packets_received'].append(sum(d.packets_received for d in swarm))
        self.metrics['packets_dropped'].append(sum(d.packets_lost for d in swarm))
        
        # Create snapshot
        snapshot = MetricSnapshot(
            timestamp=timestamp,
            packet_loss=packet_loss,
            throughput=throughput,
            latency=latency,
            signal_quality=avg_quality,
            interference_level=avg_interference,
            connectivity=connectivity,
            recovery_time=0,
            node_count=len(swarm),
            active_nodes=active
        )
        self.snapshots.append(snapshot)
        
        # Trim history
        for key in self.metrics:
            if len(self.metrics[key]) > self.history_window:
                self.metrics[key] = self.metrics[key][-self.history_window:]
                
        # Check alerts
        self._check_alerts(snapshot)
        
    def _calculate_throughput(self, swarm: List) -> float:
        """Calculate average throughput"""
        total = sum(d.packets_received for d in swarm)
        return total / max(1, len(self.timestamps))
        
    def _calculate_average_latency(self, swarm: List) -> float:
        """Calculate average latency"""
        latencies = []
        for d in swarm:
            if hasattr(d, 'link_metrics'):
                for _, metric in d.link_metrics.items():
                    if hasattr(metric, 'latency'):
                        latencies.append(metric.latency)
        return np.mean(latencies) if latencies else 50.0
        
    def _check_alerts(self, snapshot: MetricSnapshot):
        """Check for metric alerts"""
        current_time = time.time()
        if current_time - self.last_alert_time < self.alert_cooldown:
            return
            
        alerts = []
        
        if snapshot.packet_loss > self.alert_thresholds['packet_loss']:
            alerts.append({
                'type': 'high_packet_loss',
                'value': snapshot.packet_loss,
                'threshold': self.alert_thresholds['packet_loss'],
                'severity': 'warning'
            })
            
        if snapshot.latency > self.alert_thresholds['latency']:
            alerts.append({
                'type': 'high_latency',
                'value': snapshot.latency,
                'threshold': self.alert_thresholds['latency'],
                'severity': 'warning'
            })
            
        if snapshot.connectivity < self.alert_thresholds['connectivity']:
            alerts.append({
                'type': 'low_connectivity',
                'value': snapshot.connectivity,
                'threshold': self.alert_thresholds['connectivity'],
                'severity': 'critical'
            })
            
        if snapshot.signal_quality < self.alert_thresholds['signal_quality']:
            alerts.append({
                'type': 'poor_signal',
                'value': snapshot.signal_quality,
                'threshold': self.alert_thresholds['signal_quality'],
                'severity': 'warning'
            })
            
        if alerts:
            self.alerts.extend(alerts)
            self.last_alert_time = current_time
            
    def record_recovery_time(self, recovery_time: float):
        """Record recovery time metric"""
        self.metrics['recovery_time'].append(recovery_time)
        
    def record_route_change(self):
        """Record a route change event"""
        self.metrics['route_changes'].append(len(self.timestamps))
        
    def get_summary(self) -> Dict:
        """
        Get comprehensive summary of metrics
        """
        summary = {}
        for key, values in self.metrics.items():
            if values:
                summary[key] = {
                    'mean': float(np.mean(values)),
                    'std': float(np.std(values)),
                    'min': float(np.min(values)),
                    'max': float(np.max(values)),
                    'median': float(np.median(values)),
                    'count': len(values),
                    'latest': float(values[-1]) if values else 0
                }
            else:
                summary[key] = {
                    'mean': 0, 'std': 0, 'min': 0, 'max': 0,
                    'median': 0, 'count': 0, 'latest': 0
                }
        return summary
        
    def get_latest(self) -> Dict:
        """Get latest metrics"""
        return {
            key: values[-1] if values else 0
            for key, values in self.metrics.items()
        }
        
    def get_trend(self, metric: str, window: int = 10) -> Dict:
        """
        Get trend for a specific metric
        """
        if metric not in self.metrics:
            return {'status': 'metric_not_found'}
            
        values = self.metrics[metric]
        if len(values) < window:
            return {'status': 'insufficient_data'}
            
        recent = values[-window:]
        first_half = np.mean(recent[:window//2])
        second_half = np.mean(recent[window//2:])
        
        trend = 'stable'
        if second_half > first_half * 1.1:
            trend = 'increasing'
        elif second_half < first_half * 0.9:
            trend = 'decreasing'
            
        return {
            'metric': metric,
            'trend': trend,
            'rate': (second_half - first_half) / window,
            'current': recent[-1],
            'average': np.mean(recent),
            'window': window
        }
        
    def get_alerts(self) -> List[Dict]:
        """Get all alerts"""
        return self.alerts
        
    def clear_alerts(self):
        """Clear alerts"""
        self.alerts = []
        
    def export(self, filename: str):
        """Export metrics to JSON file"""
        data = {
            'metrics': self.metrics,
            'timestamps': self.timestamps,
            'summary': self.get_summary(),
            'alerts': self.alerts,
            'snapshots': [
                {
                    'timestamp': s.timestamp,
                    'packet_loss': s.packet_loss,
                    'throughput': s.throughput,
                    'latency': s.latency,
                    'signal_quality': s.signal_quality,
                    'interference_level': s.interference_level,
                    'connectivity': s.connectivity,
                    'node_count': s.node_count,
                    'active_nodes': s.active_nodes
                }
                for s in self.snapshots[-50:]  # Last 50 snapshots
            ]
        }
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
            
    def import_from_file(self, filename: str):
        """Import metrics from JSON file"""
        with open(filename, 'r') as f:
            data = json.load(f)
            
        self.metrics = data.get('metrics', self.metrics)
        self.timestamps = data.get('timestamps', self.timestamps)
        self.alerts = data.get('alerts', [])
        
    def reset(self):
        """Reset all metrics"""
        for key in self.metrics:
            self.metrics[key] = []
        self.timestamps = []
        self.snapshots = []
        self.alerts = []
        self.start_time = time.time()
        
    def get_health_score(self) -> float:
        """
        Calculate overall system health score
        """
        latest = self.get_latest()
        
        # Weighted health score
        scores = {
            'packet_loss': 1 - min(1, latest.get('packet_loss', 0) * 2),
            'connectivity': latest.get('connectivity', 0),
            'signal_quality': latest.get('signal_quality', 0.5),
            'throughput': min(1, latest.get('throughput', 50) / 100)
        }
        
        weights = {
            'packet_loss': 0.30,
            'connectivity': 0.25,
            'signal_quality': 0.25,
            'throughput': 0.20
        }
        
        health = sum(scores[k] * weights[k] for k in weights)
        return max(0, min(1, health))
        
    def get_system_status(self) -> str:
        """
        Get overall system status
        """
        health = self.get_health_score()
        alerts = self.get_alerts()
        
        critical_alerts = [a for a in alerts if a.get('severity') == 'critical']
        
        if critical_alerts:
            return 'CRITICAL'
        elif health < 0.4:
            return 'POOR'
        elif health < 0.6:
            return 'DEGRADED'
        elif health < 0.8:
            return 'FAIR'
        else:
            return 'HEALTHY'
            
    def print_summary(self):
        """Print summary to console"""
        summary = self.get_summary()
        status = self.get_system_status()
        health = self.get_health_score()
        
        print("\n" + "="*60)
        print("RAVEN-NET METRICS SUMMARY")
        print("="*60)
        print(f"System Status: {status}")
        print(f"Health Score: {health:.3f}")
        print(f"Alerts: {len(self.alerts)}")
        print("\nMetric Statistics:")
        print("-"*40)
        
        for key, stats in summary.items():
            if stats['count'] > 0:
                print(f"  {key}:")
                print(f"    Mean: {stats['mean']:.4f}")
                print(f"    Min:  {stats['min']:.4f}")
                print(f"    Max:  {stats['max']:.4f}")
                print(f"    Latest: {stats['latest']:.4f}")
                
        print("="*60)