#!/usr/bin/env python3
"""
RAVEN-NET Main Simulation
Complete system simulation with all components
"""

import time
import random
import json
import os
import matplotlib.pyplot as plt
from typing import List, Dict

from core.drone_node import DroneNode
from core.mesh_network import MeshNetwork
from cisa_protocol import ChannelOptimizer
from simulation.interference_field import InterferenceField
from simulation.jammer_simulator import Jammer
from simulation.mobility_model import MobilityModel
from simulation.network_visualizer import NetworkVisualizer
from utils.metrics import Metrics
from utils.logger import Logger


class RAVENNETSimulation:
    """
    Complete RAVEN-NET simulation
    """
    
    def __init__(self, config_file: str = "config/swarm_config.json"):
        self.config = self._load_config(config_file)
        self.drones: List[DroneNode] = []
        self.mesh_network = MeshNetwork()
        self.interference_field = InterferenceField()
        self.jammer = Jammer(power=0.8, frequency=2.4)
        self.mobility = MobilityModel()
        self.visualizer = NetworkVisualizer()
        self.metrics = Metrics()
        self.logger = Logger(level=Logger.INFO)
        self.channel_optimizer = ChannelOptimizer()
        
        self.simulation_time = 0
        self.is_running = False
        self.events = []
        
        # Create results directory if it doesn't exist
        os.makedirs("results", exist_ok=True)
        
    def _load_config(self, config_file: str) -> Dict:
        """Load configuration from file"""
        try:
            with open(config_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Config file {config_file} not found. Using default config.")
            # Use default config
            return {
                "num_drones": 8,
                "simulation_steps": 200,
                "area_size": 1000,
                "communication_range": 300,
                "interference_threshold": 0.5,
                "jamming_threshold": 0.8,
                "heartbeat_interval": 1.0,
                "heartbeat_timeout": 5.0,
                "channels": [2.4, 2.42, 2.44, 2.46, 2.48],
                "power_levels": [10, 15, 20, 25, 30]
            }
            
    def initialize(self):
        """
        Initialize simulation
        """
        self.logger.info("=" * 60)
        self.logger.info("Initializing RAVEN-NET Simulation")
        self.logger.info("=" * 60)
        
        # Create drones
        num_drones = self.config.get("num_drones", 8)
        area_size = self.config.get("area_size", 1000)
        
        for i in range(num_drones):
            position = (
                random.uniform(0, area_size),
                random.uniform(0, area_size),
                random.uniform(50, 200)
            )
            drone = DroneNode(i, position)
            drone.communication_range = self.config.get("communication_range", 300)
            self.drones.append(drone)
            
        # Build mesh topology
        self.mesh_network.build_topology(self.drones, self.config.get("communication_range", 300))
        
        # Add interference sources
        self.interference_field.add_interference_source((200, 300, 100), 0.6, 2.4)
        self.interference_field.add_interference_source((700, 600, 100), 0.4, 2.45)
        
        self.logger.info(f"✅ Initialized {num_drones} drones")
        self.logger.info(f"📡 Area: {area_size}x{area_size}m")
        self.logger.info(f"📶 Communication Range: {self.config.get('communication_range', 300)}m")
        self.is_running = True
        
    def step(self):
        """
        Execute one simulation step
        """
        self.simulation_time += 1
        
        # 1. Update positions
        self._update_positions()
        
        # 2. Sense environment
        self._sense_environment()
        
        # 3. Run CISA protocol
        self._run_cisa_protocol()
        
        # 4. Run AI analysis
        self._run_ai_analysis()
        
        # 5. Update routing
        self._update_routing()
        
        # 6. Check resilience
        self._check_resilience()
        
        # 7. Check for jamming
        self._check_jamming()
        
        # 8. Collect metrics
        self.metrics.collect(self.drones)
        
        # Log progress
        if self.simulation_time % 20 == 0:
            self._log_status()
            
    def _update_positions(self):
        """Update drone positions"""
        for drone in self.drones:
            speed = random.uniform(5, 15)
            new_pos = self.mobility.move(drone.position, speed)
            drone.update_position(new_pos)
            
    def _sense_environment(self):
        """Sense environmental conditions"""
        for drone in self.drones:
            # Get signal from interference field
            signal = self.interference_field.get_signal(drone.position)
            
            # Apply jamming
            if self.jammer.is_active and self.jammer.check_active():
                signal -= self.jammer.get_current_power() * 30
                
            # Sense environment
            drone.sense_environment(self.interference_field)
            
    def _run_cisa_protocol(self):
        """Run CISA protocol"""
        for drone in self.drones:
            # Check interference level
            if len(drone.signal_history) > 0:
                interference = drone.signal_history[-1].get('interference', 0)
                
                # If high interference, share with swarm
                if interference > 0.5:
                    result = drone.run_cisa_protocol(self.drones)
                    if result and result.get('adaptation', {}).get('action') == 'adapt':
                        self.events.append({
                            'time': self.simulation_time,
                            'type': 'cisa_adaptation',
                            'node': drone.node_id,
                            'interference': interference
                        })
                    
    def _run_ai_analysis(self):
        """Run AI analysis"""
        for drone in self.drones:
            if len(drone.signal_history) > 20:
                analysis = drone.run_ai_analysis()
                
                # Log significant findings
                if analysis and analysis.get('jamming_prediction', {}).get('probability', 0) > 0.7:
                    self.logger.warning(f"⚠️ Jamming predicted on drone {drone.node_id}")
                    self.events.append({
                        'time': self.simulation_time,
                        'type': 'jamming_prediction',
                        'node': drone.node_id,
                        'probability': analysis['jamming_prediction']['probability']
                    })
                    
    def _update_routing(self):
        """Update routing tables"""
        for drone in self.drones:
            drone.update_routing(self.drones)
            
    def _check_resilience(self):
        """Check resilience system"""
        for drone in self.drones:
            status = drone.check_resilience()
            
            # Record recovery times
            if status.get('state') == 'recovering':
                self.metrics.record_recovery_time(self.simulation_time)
                self.events.append({
                    'time': self.simulation_time,
                    'type': 'recovery',
                    'node': drone.node_id
                })
                
            # Record fallback events
            if status.get('state') == 'fallback':
                self.events.append({
                    'time': self.simulation_time,
                    'type': 'fallback_activated',
                    'node': drone.node_id
                })
                
    def _check_jamming(self):
        """Check and manage jamming"""
        # Check if jamming should be activated
        if self.simulation_time == 50:
            self.jammer.start_attack(duration=30, pattern='burst')
            self.logger.warning("🚨 JAMMING ATTACK STARTED!")
            self.events.append({
                'time': self.simulation_time,
                'type': 'jamming_started'
            })
            
        if self.simulation_time == 80:
            self.jammer.stop_attack()
            self.logger.info("✅ Jamming attack ended")
            self.events.append({
                'time': self.simulation_time,
                'type': 'jamming_ended'
            })
            
    def _log_status(self):
        """Log current status"""
        summary = self.metrics.get_latest()
        self.logger.info(
            f"📊 Step {self.simulation_time}: "
            f"Loss={summary.get('packet_loss', 0):.2f}, "
            f"Connectivity={summary.get('connectivity', 0):.2f}, "
            f"Quality={summary.get('signal_quality', 0):.2f}"
        )
        
    def run(self, steps: int = None): # type: ignore
        """
        Run the simulation
        """
        if steps is None:
            steps = self.config.get("simulation_steps", 200)
            
        self.logger.info(f"▶️ Starting simulation for {steps} steps")
        self.logger.info("-" * 60)
        
        for step in range(steps):
            if not self.is_running:
                break
            self.step()
            
        self.logger.info("=" * 60)
        self.logger.info("✅ Simulation completed!")
        
    def visualize_results(self):
        """
        Visualize simulation results
        """
        try:
            # 1. Visualize final topology
            self.visualizer.visualize_topology(self.drones, "RAVEN-NET Final Topology")
        except Exception as e:
            self.logger.error(f"Error visualizing topology: {e}")
        
        try:
            # 2. Visualize interference
            self.visualizer.visualize_interference(self.interference_field)
        except Exception as e:
            self.logger.error(f"Error visualizing interference: {e}")
        
        # 3. Export metrics
        self.metrics.export("results/metrics.json")
        
        # 4. Export events
        with open("results/events.json", "w") as f:
            json.dump(self.events, f, indent=2)
        
        # 5. Print summary
        summary = self.metrics.get_summary()
        print("\n" + "="*60)
        print("📊 RAVEN-NET SIMULATION SUMMARY")
        print("="*60)
        print(f"Total Steps: {self.simulation_time}")
        print(f"Total Drones: {len(self.drones)}")
        print(f"Total Events: {len(self.events)}")
        print("\nMetric Statistics:")
        print("-"*40)
        for key, values in summary.items():
            if values['count'] > 0:
                print(f"\n  {key.upper()}:")
                print(f"    Mean: {values['mean']:.4f}")
                print(f"    Std:  {values['std']:.4f}")
                print(f"    Min:  {values['min']:.4f}")
                print(f"    Max:  {values['max']:.4f}")
        print("="*60)
            
    def get_report(self) -> Dict:
        """
        Generate simulation report
        """
        return {
            'configuration': self.config,
            'summary': self.metrics.get_summary(),
            'events': self.events,
            'simulation_time': self.simulation_time,
            'num_drones': len(self.drones),
            'alerts': self.logger.get_errors()
        }


def main():
    """
    Main entry point
    """
    print("="*60)
    print("🚁 RAVEN-NET Simulation")
    print("Adaptive Anti-Jamming Wireless Mesh Communication Framework")
    print("="*60)
    print()
    
    # Create and initialize simulation
    sim = RAVENNETSimulation()
    sim.initialize()
    
    print()
    
    # Run simulation
    sim.run(steps=200)
    
    print()
    
    # Visualize results
    sim.visualize_results()
    
    # Export report
    report = sim.get_report()
    with open("results/simulation_report.json", "w") as f:
        json.dump(report, f, indent=2)
        
    print("\n✅ Simulation completed successfully!")
    print("📊 Results saved to results/ directory")
    print("   - metrics.json")
    print("   - events.json")
    print("   - simulation_report.json")


if __name__ == "__main__":
    main()