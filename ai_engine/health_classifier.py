"""
Health Classifier - AI-powered system health classification
RAVEN-NET Health Monitoring Module
"""

import time
import numpy as np
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum


class HealthStatus(Enum):
    """System health status levels"""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    DEGRADED = "degraded"
    POOR = "poor"
    CRITICAL = "critical"
    UNKNOWN = "unknown"


@dataclass
class HealthMetrics:
    """Comprehensive health metrics for a node"""
    signal_quality: float          # 0-1
    packet_loss_rate: float        # 0-1
    latency: float                 # ms
    throughput: float              # Mbps
    interference_level: float      # 0-1
    battery_level: float           # 0-100
    connection_stability: float    # 0-1
    neighbor_count: int
    error_rate: float              # 0-1
    cpu_usage: float               # 0-100
    memory_usage: float            # 0-100
    timestamp: float


class HealthClassifier:
    """
    AI-powered health classification system
    Analyzes multiple metrics to determine system health
    """
    
    def __init__(self):
        self.classification_history = []
        self.health_thresholds = {
            'excellent': 0.90,
            'good': 0.75,
            'fair': 0.55,
            'degraded': 0.35,
            'poor': 0.20,
            'critical': 0.0
        }
        self.weights = {
            'signal_quality': 0.25,
            'packet_loss_rate': 0.20,
            'latency': 0.15,
            'throughput': 0.15,
            'interference_level': 0.10,
            'connection_stability': 0.10,
            'battery_level': 0.05
        }
        self.moving_average_window = 10
        self.alert_history = []
        self.current_status = HealthStatus.UNKNOWN
        
    def classify(self, metrics: Dict) -> Dict:
        """
        Classify system health based on provided metrics
        
        Args:
            metrics: Dictionary containing health metrics
            
        Returns:
            Dictionary with classification results
        """
        # Extract or create HealthMetrics
        health_metrics = self._extract_metrics(metrics)
        
        # Calculate individual scores
        scores = self._calculate_scores(health_metrics)
        
        # Calculate overall health score
        overall_score = self._calculate_overall_score(scores)
        
        # Determine health status
        status = self._determine_status(overall_score)
        
        # Generate alerts if needed
        alerts = self._generate_alerts(health_metrics, scores)
        
        # Create result
        result = {
            'status': status.value,
            'overall_score': overall_score,
            'scores': scores,
            'metrics': health_metrics.__dict__,
            'alerts': alerts,
            'confidence': self._calculate_confidence(health_metrics),
            'trend': self._analyze_trend(),
            'recommendations': self._generate_recommendations(status, scores),
            'timestamp': time.time()
        }
        
        # Store history
        self.classification_history.append(result)
        if len(self.classification_history) > 100:
            self.classification_history = self.classification_history[-100:]
            
        if alerts:
            self.alert_history.extend(alerts)
            
        self.current_status = status
        
        return result
    
    def _extract_metrics(self, data: Dict) -> HealthMetrics:
        """
        Extract health metrics from input data
        """
        # Get values with defaults
        signal_quality = data.get('signal_quality', 0.5)
        packet_loss = data.get('packet_loss_rate', 0.0)
        latency = data.get('latency', 50.0)
        throughput = data.get('throughput', 50.0)
        interference = data.get('interference_level', 0.0)
        battery = data.get('battery_level', 80.0)
        stability = data.get('connection_stability', 0.8)
        neighbors = data.get('neighbor_count', 0)
        error_rate = data.get('error_rate', 0.0)
        cpu = data.get('cpu_usage', 50.0)
        memory = data.get('memory_usage', 50.0)
        
        # Clamp values to valid ranges
        signal_quality = max(0, min(1, signal_quality))
        packet_loss = max(0, min(1, packet_loss))
        latency = max(0, latency)
        throughput = max(0, throughput)
        interference = max(0, min(1, interference))
        battery = max(0, min(100, battery))
        stability = max(0, min(1, stability))
        neighbors = max(0, neighbors)
        error_rate = max(0, min(1, error_rate))
        cpu = max(0, min(100, cpu))
        memory = max(0, min(100, memory))
        
        return HealthMetrics(
            signal_quality=signal_quality,
            packet_loss_rate=packet_loss,
            latency=latency,
            throughput=throughput,
            interference_level=interference,
            battery_level=battery,
            connection_stability=stability,
            neighbor_count=neighbors,
            error_rate=error_rate,
            cpu_usage=cpu,
            memory_usage=memory,
            timestamp=time.time()
        )
    
    def _calculate_scores(self, metrics: HealthMetrics) -> Dict:
        """
        Calculate individual health scores for each metric
        """
        scores = {}
        
        # Signal quality score (higher is better)
        scores['signal_quality'] = metrics.signal_quality
        
        # Packet loss score (lower is better)
        scores['packet_loss'] = 1 - metrics.packet_loss_rate
        
        # Latency score (lower is better)
        if metrics.latency < 10:
            scores['latency'] = 1.0
        elif metrics.latency < 50:
            scores['latency'] = 1 - (metrics.latency - 10) / 40
        elif metrics.latency < 100:
            scores['latency'] = 0.5 - (metrics.latency - 50) / 100
        else:
            scores['latency'] = max(0, 0.2 - (metrics.latency - 100) / 200)
            
        # Throughput score (higher is better)
        if metrics.throughput >= 80:
            scores['throughput'] = 1.0
        elif metrics.throughput >= 50:
            scores['throughput'] = 0.7 + (metrics.throughput - 50) / 100
        elif metrics.throughput >= 20:
            scores['throughput'] = 0.4 + (metrics.throughput - 20) / 100
        else:
            scores['throughput'] = metrics.throughput / 50
            
        # Interference score (lower is better)
        scores['interference'] = 1 - metrics.interference_level
        
        # Connection stability score
        scores['stability'] = metrics.connection_stability
        
        # Battery score (higher is better)
        if metrics.battery_level >= 50:
            scores['battery'] = 1.0
        elif metrics.battery_level >= 30:
            scores['battery'] = 0.5 + (metrics.battery_level - 30) / 40
        else:
            scores['battery'] = metrics.battery_level / 60
            
        # Neighbors score (more is better, capped at 5)
        neighbor_score = min(1.0, metrics.neighbor_count / 5)
        scores['neighbors'] = neighbor_score
        
        # Error rate score (lower is better)
        scores['errors'] = 1 - metrics.error_rate
        
        # CPU score (lower is better)
        if metrics.cpu_usage < 50:
            scores['cpu'] = 1.0
        elif metrics.cpu_usage < 75:
            scores['cpu'] = 1 - (metrics.cpu_usage - 50) / 50
        else:
            scores['cpu'] = max(0, 0.3 - (metrics.cpu_usage - 75) / 50)
            
        # Memory score (lower is better)
        if metrics.memory_usage < 60:
            scores['memory'] = 1.0
        elif metrics.memory_usage < 80:
            scores['memory'] = 1 - (metrics.memory_usage - 60) / 40
        else:
            scores['memory'] = max(0, 0.4 - (metrics.memory_usage - 80) / 40)
            
        return scores
    
    def _calculate_overall_score(self, scores: Dict) -> float:
        """
        Calculate weighted overall health score
        """
        weighted_sum = 0
        total_weight = 0
        
        for metric, score in scores.items():
            weight = self.weights.get(metric, 0.05)
            weighted_sum += score * weight
            total_weight += weight
            
        if total_weight == 0:
            return 0.5
            
        overall = weighted_sum / total_weight
        
        # Apply additional penalties for critical conditions
        # Severe packet loss penalty
        if scores.get('packet_loss', 1.0) < 0.3:
            overall *= 0.7
            
        # Severe interference penalty
        if scores.get('interference', 1.0) < 0.3:
            overall *= 0.8
            
        # Low battery penalty
        if scores.get('battery', 1.0) < 0.3:
            overall *= 0.9
            
        return max(0, min(1, overall))
    
    def _determine_status(self, score: float) -> HealthStatus:
        """
        Determine health status based on overall score
        """
        if score >= self.health_thresholds['excellent']:
            return HealthStatus.EXCELLENT
        elif score >= self.health_thresholds['good']:
            return HealthStatus.GOOD
        elif score >= self.health_thresholds['fair']:
            return HealthStatus.FAIR
        elif score >= self.health_thresholds['degraded']:
            return HealthStatus.DEGRADED
        elif score >= self.health_thresholds['poor']:
            return HealthStatus.POOR
        else:
            return HealthStatus.CRITICAL
    
    def _generate_alerts(self, metrics: HealthMetrics, scores: Dict) -> List[Dict]:
        """
        Generate alerts for critical health conditions
        """
        alerts = []
        
        # Critical signal quality
        if metrics.signal_quality < 0.3:
            alerts.append({
                'severity': 'critical',
                'type': 'signal_quality',
                'message': f'Signal quality critically low: {metrics.signal_quality:.2f}',
                'value': metrics.signal_quality,
                'threshold': 0.3
            })
            
        # High packet loss
        if metrics.packet_loss_rate > 0.5:
            alerts.append({
                'severity': 'critical' if metrics.packet_loss_rate > 0.7 else 'warning',
                'type': 'packet_loss',
                'message': f'High packet loss: {metrics.packet_loss_rate*100:.1f}%',
                'value': metrics.packet_loss_rate,
                'threshold': 0.5
            })
            
        # High latency
        if metrics.latency > 100:
            alerts.append({
                'severity': 'critical' if metrics.latency > 200 else 'warning',
                'type': 'latency',
                'message': f'High latency: {metrics.latency:.1f}ms',
                'value': metrics.latency,
                'threshold': 100
            })
            
        # High interference
        if metrics.interference_level > 0.6:
            alerts.append({
                'severity': 'critical' if metrics.interference_level > 0.8 else 'warning',
                'type': 'interference',
                'message': f'High interference: {metrics.interference_level:.2f}',
                'value': metrics.interference_level,
                'threshold': 0.6
            })
            
        # Low battery
        if metrics.battery_level < 20:
            alerts.append({
                'severity': 'critical' if metrics.battery_level < 10 else 'warning',
                'type': 'battery',
                'message': f'Low battery: {metrics.battery_level:.1f}%',
                'value': metrics.battery_level,
                'threshold': 20
            })
            
        # Connection instability
        if metrics.connection_stability < 0.4:
            alerts.append({
                'severity': 'critical' if metrics.connection_stability < 0.2 else 'warning',
                'type': 'stability',
                'message': f'Connection instability: {metrics.connection_stability:.2f}',
                'value': metrics.connection_stability,
                'threshold': 0.4
            })
            
        # Low neighbor count
        if metrics.neighbor_count < 2:
            alerts.append({
                'severity': 'warning',
                'type': 'connectivity',
                'message': f'Low neighbor count: {metrics.neighbor_count}',
                'value': metrics.neighbor_count,
                'threshold': 2
            })
            
        return alerts
    
    def _calculate_confidence(self, metrics: HealthMetrics) -> float:
        """
        Calculate confidence in the health classification
        """
        # More data points = higher confidence
        history_length = len(self.classification_history)
        confidence = min(1.0, history_length / 20)
        
        # Reduce confidence if metrics are noisy
        # Check metric consistency
        metrics_available = sum(1 for v in metrics.__dict__.values() if v is not None)
        total_metrics = len(metrics.__dict__)
        completeness = metrics_available / total_metrics
        
        confidence *= completeness
        
        # Reduce confidence if metrics are at extremes
        if metrics.signal_quality == 0 or metrics.signal_quality == 1:
            confidence *= 0.8
            
        return max(0, min(1, confidence))
    
    def _analyze_trend(self) -> Dict:
        """
        Analyze health trends from history
        """
        if len(self.classification_history) < 5:
            return {
                'trend': 'insufficient_data',
                'direction': 'stable',
                'rate': 0
            }
            
        # Get recent scores
        recent_scores = [h['overall_score'] for h in self.classification_history[-10:]]
        
        if len(recent_scores) < 5:
            return {
                'trend': 'insufficient_data',
                'direction': 'stable',
                'rate': 0
            }
            
        # Calculate trend
        first_half = np.mean(recent_scores[:len(recent_scores)//2])
        second_half = np.mean(recent_scores[len(recent_scores)//2:])
        
        rate = (second_half - first_half) / len(recent_scores)
        
        if rate > 0.01:
            direction = 'improving'
        elif rate < -0.01:
            direction = 'degrading'
        else:
            direction = 'stable'
            
        return {
            'trend': direction,
            'direction': direction,
            'rate': rate,
            'current': recent_scores[-1] if recent_scores else 0
        }
    
    def _generate_recommendations(self, status: HealthStatus, scores: Dict) -> List[str]:
        """
        Generate actionable recommendations based on health status
        """
        recommendations = []
        
        if status == HealthStatus.EXCELLENT:
            recommendations.append("System healthy - maintain current configuration")
            
        elif status == HealthStatus.GOOD:
            recommendations.append("System in good condition - monitor closely")
            
        elif status == HealthStatus.FAIR:
            recommendations.append("Consider preventive maintenance")
            
            if scores.get('packet_loss', 1.0) < 0.6:
                recommendations.append("Optimize routing to reduce packet loss")
                
            if scores.get('interference', 1.0) < 0.6:
                recommendations.append("Consider channel change to reduce interference")
                
        elif status == HealthStatus.DEGRADED:
            recommendations.append("⚠️ System degraded - immediate action recommended")
            
            if scores.get('signal_quality', 0.5) < 0.4:
                recommendations.append("Check antenna and reposition drone")
                
            if scores.get('packet_loss', 1.0) < 0.4:
                recommendations.append("Increase transmission power or find alternative route")
                
            if scores.get('interference', 1.0) < 0.4:
                recommendations.append("Switch to backup frequency channel")
                
            if scores.get('battery', 1.0) < 0.4:
                recommendations.append("Return to base for charging")
                
        elif status == HealthStatus.POOR:
            recommendations.append("⚠️⚠️ System in poor condition - urgent action required!")
            
            if scores.get('signal_quality', 0.5) < 0.2:
                recommendations.append("CRITICAL: Signal lost - activate fallback mode")
                
            if scores.get('packet_loss', 1.0) < 0.2:
                recommendations.append("CRITICAL: High packet loss - switch to backup system")
                
            recommendations.append("Activate autonomous recovery protocols")
            
        elif status == HealthStatus.CRITICAL:
            recommendations.append("🚨 CRITICAL: System failure imminent!")
            recommendations.append("Immediate action: Activate emergency fallback")
            recommendations.append("Return to home position if possible")
            recommendations.append("Alert ground control station")
            
        return recommendations
    
    def get_status_emoji(self, status: HealthStatus) -> str:
        """
        Get emoji representation of health status
        """
        emojis = {
            HealthStatus.EXCELLENT: "✅",
            HealthStatus.GOOD: "🟢",
            HealthStatus.FAIR: "🟡",
            HealthStatus.DEGRADED: "🟠",
            HealthStatus.POOR: "🔴",
            HealthStatus.CRITICAL: "🚨",
            HealthStatus.UNKNOWN: "❓"
        }
        return emojis.get(status, "❓")
    
    def get_color_code(self, status: HealthStatus) -> str:
        """
        Get color code for health status (for visualization)
        """
        colors = {
            HealthStatus.EXCELLENT: "#00ff00",
            HealthStatus.GOOD: "#00aa00",
            HealthStatus.FAIR: "#ffaa00",
            HealthStatus.DEGRADED: "#ff6600",
            HealthStatus.POOR: "#ff0000",
            HealthStatus.CRITICAL: "#cc0000",
            HealthStatus.UNKNOWN: "#888888"
        }
        return colors.get(status, "#888888")
    
    def get_summary(self, recent_count: int = 10) -> Dict:
        """
        Get summary of recent classifications
        """
        if not self.classification_history:
            return {'status': 'no_data'}
            
        recent = self.classification_history[-recent_count:]
        
        # Count status occurrences
        status_counts = {}
        for h in recent:
            status = h.get('status', 'unknown')
            status_counts[status] = status_counts.get(status, 0) + 1
            
        # Calculate average scores
        avg_score = np.mean([h.get('overall_score', 0.5) for h in recent])
        
        # Get latest status
        latest = recent[-1]
        
        return {
            'current_status': latest.get('status'),
            'current_score': latest.get('overall_score'),
            'average_score': avg_score,
            'status_distribution': status_counts,
            'total_classifications': len(self.classification_history),
            'alerts_count': len(self.alert_history),
            'trend': self._analyze_trend()
        }


# === DEMONSTRATION ===
def demonstrate_health_classifier():
    """
    Demonstrate the Health Classifier with example data
    """
    print("=" * 60)
    print("RAVEN-NET Health Classifier Demonstration")
    print("=" * 60)
    
    classifier = HealthClassifier()
    
    # Test scenarios
    test_scenarios = [
        {
            'signal_quality': 0.95,
            'packet_loss_rate': 0.02,
            'latency': 8.0,
            'throughput': 90.0,
            'interference_level': 0.05,
            'battery_level': 85.0,
            'connection_stability': 0.95,
            'neighbor_count': 5,
            'error_rate': 0.01,
            'cpu_usage': 30.0,
            'memory_usage': 40.0,
            'description': 'Excellent condition'
        },
        {
            'signal_quality': 0.70,
            'packet_loss_rate': 0.12,
            'latency': 30.0,
            'throughput': 60.0,
            'interference_level': 0.20,
            'battery_level': 65.0,
            'connection_stability': 0.75,
            'neighbor_count': 4,
            'error_rate': 0.05,
            'cpu_usage': 55.0,
            'memory_usage': 60.0,
            'description': 'Good but some degradation'
        },
        {
            'signal_quality': 0.40,
            'packet_loss_rate': 0.35,
            'latency': 80.0,
            'throughput': 30.0,
            'interference_level': 0.50,
            'battery_level': 40.0,
            'connection_stability': 0.45,
            'neighbor_count': 2,
            'error_rate': 0.15,
            'cpu_usage': 70.0,
            'memory_usage': 75.0,
            'description': 'Degraded condition'
        },
        {
            'signal_quality': 0.15,
            'packet_loss_rate': 0.65,
            'latency': 150.0,
            'throughput': 10.0,
            'interference_level': 0.75,
            'battery_level': 15.0,
            'connection_stability': 0.15,
            'neighbor_count': 1,
            'error_rate': 0.40,
            'cpu_usage': 85.0,
            'memory_usage': 90.0,
            'description': 'Critical condition'
        }
    ]
    
    print("\nTesting different health scenarios:\n")
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"Scenario {i}: {scenario['description']}")
        print("-" * 40)
        
        result = classifier.classify(scenario)
        
        emoji = classifier.get_status_emoji(HealthStatus(result['status']))
        print(f"  Status: {emoji} {result['status'].upper()}")
        print(f"  Score: {result['overall_score']:.3f}")
        print(f"  Confidence: {result['confidence']:.3f}")
        
        if result['alerts']:
            print("  Alerts:")
            for alert in result['alerts']:
                print(f"    ⚠️ [{alert['severity']}] {alert['message']}")
                
        print(f"  Trend: {result['trend']['direction']}")
        
        if result['recommendations']:
            print("  Recommendations:")
            for rec in result['recommendations'][:3]:
                print(f"    → {rec}")
                
        print()
        
    # Summary
    print("=" * 60)
    print("Health Summary:")
    summary = classifier.get_summary()
    print(f"  Current Status: {summary['current_status']}")
    print(f"  Average Score: {summary['average_score']:.3f}")
    print(f"  Total Classifications: {summary['total_classifications']}")
    print(f"  Total Alerts: {summary['alerts_count']}")
    print(f"  Trend: {summary['trend']['direction']}")
    print("=" * 60)


if __name__ == "__main__":
    demonstrate_health_classifier()