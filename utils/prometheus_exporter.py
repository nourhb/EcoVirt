"""Prometheus metrics exporter for EcoVirt."""
from prometheus_client import start_http_server, Gauge, Counter, Histogram
from utils.logger import setup_logger
import threading

logger = setup_logger("prometheus_exporter")

# Metrics
pue_gauge = Gauge('ecovirt_pue', 'Power Usage Effectiveness', ['node'])
energy_total = Counter('ecovirt_energy_kwh_total', 'Total energy consumed in kWh', ['node'])
co2_saved_total = Counter('ecovirt_co2_saved_kg_total', 'Total CO2 saved in kg')
migrations_total = Counter('ecovirt_migrations_total', 'Total number of VM migrations')
migration_duration = Histogram('ecovirt_migration_duration_seconds', 'VM migration duration in seconds')
rl_reward = Gauge('ecovirt_rl_reward', 'RL agent reward')

class PrometheusExporter:
    """Prometheus metrics exporter."""
    
    def __init__(self, port: int = 8000):
        self.port = port
        self.server_started = False
    
    def start(self):
        """Start Prometheus HTTP server."""
        if not self.server_started:
            try:
                start_http_server(self.port)
                self.server_started = True
                logger.info(f"Prometheus exporter started on port {self.port}")
            except Exception as e:
                logger.error(f"Failed to start Prometheus exporter: {e}")
    
    def update_pue(self, node: str, value: float):
        """Update PUE metric."""
        pue_gauge.labels(node=node).set(value)
    
    def increment_energy(self, node: str, amount: float):
        """Increment energy consumption counter."""
        energy_total.labels(node=node).inc(amount)
    
    def increment_co2_saved(self, amount: float):
        """Increment CO2 saved counter."""
        co2_saved_total.inc(amount)
    
    def increment_migrations(self):
        """Increment migration counter."""
        migrations_total.inc()
    
    def record_migration_duration(self, duration: float):
        """Record migration duration."""
        migration_duration.observe(duration)
    
    def update_rl_reward(self, reward: float):
        """Update RL reward gauge."""
        rl_reward.set(reward)

# Global exporter instance
exporter = PrometheusExporter()

