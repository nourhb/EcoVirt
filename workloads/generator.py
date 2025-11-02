"""Synthetic workload generator for testing."""
import psutil
import time
import random
import threading
from typing import Optional
from utils.logger import setup_logger

logger = setup_logger("workload_generator")

class WorkloadGenerator:
    """Generates synthetic CPU and memory workloads."""
    
    def __init__(self, pattern: str = "spike"):
        """
        Initialize workload generator.
        
        Args:
            pattern: Workload pattern - 'spike', 'random', 'steady', 'wave'
        """
        self.pattern = pattern
        self.running = False
        self.thread: Optional[threading.Thread] = None
        self.target_cpu = 50.0
        self.target_mem = 40.0
    
    def _cpu_intensive_task(self, duration: float = 1.0, intensity: float = 1.0):
        """Run CPU-intensive task."""
        end_time = time.time() + duration
        iterations = int(1000000 * intensity)
        
        while time.time() < end_time:
            # CPU-intensive computation
            _ = sum([x * x for x in range(iterations)])
            time.sleep(0.01)
    
    def _memory_intensive_task(self, size_mb: int = 100):
        """Allocate memory."""
        data = bytearray(size_mb * 1024 * 1024)
        return data
    
    def _generate_spike_pattern(self):
        """Generate spike pattern workload."""
        while self.running:
            # Random spikes
            if random.random() < 0.3:  # 30% chance of spike
                intensity = random.uniform(0.8, 1.0)
                duration = random.uniform(5, 15)
                logger.info(f"Generating CPU spike: {intensity*100:.0f}% for {duration:.1f}s")
                self._cpu_intensive_task(duration, intensity)
            else:
                time.sleep(random.uniform(1, 5))
    
    def _generate_random_pattern(self):
        """Generate random workload pattern."""
        while self.running:
            intensity = random.uniform(0.2, 0.9)
            duration = random.uniform(2, 10)
            self._cpu_intensive_task(duration, intensity)
            time.sleep(random.uniform(1, 3))
    
    def _generate_steady_pattern(self):
        """Generate steady workload."""
        while self.running:
            self._cpu_intensive_task(1.0, 0.5)
            time.sleep(0.5)
    
    def _generate_wave_pattern(self):
        """Generate wave/sine pattern workload."""
        import math
        t = 0
        while self.running:
            intensity = 0.5 + 0.4 * math.sin(t)
            self._cpu_intensive_task(1.0, intensity)
            t += 0.1
            time.sleep(1.0)
    
    def start(self):
        """Start workload generation in background thread."""
        if self.running:
            logger.warning("Workload generator already running")
            return
        
        self.running = True
        
        pattern_methods = {
            "spike": self._generate_spike_pattern,
            "random": self._generate_random_pattern,
            "steady": self._generate_steady_pattern,
            "wave": self._generate_wave_pattern
        }
        
        method = pattern_methods.get(self.pattern, self._generate_random_pattern)
        
        self.thread = threading.Thread(target=method, daemon=True)
        self.thread.start()
        logger.info(f"Started workload generator with pattern: {self.pattern}")
    
    def stop(self):
        """Stop workload generation."""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        logger.info("Stopped workload generator")
    
    def set_target_load(self, cpu_percent: float, mem_percent: float):
        """Set target CPU and memory load."""
        self.target_cpu = max(0, min(100, cpu_percent))
        self.target_mem = max(0, min(100, mem_percent))
        logger.info(f"Target load set: CPU={self.target_cpu}%, MEM={self.target_mem}%")

def simulate_spike():
    """Quick spike simulation function."""
    generator = WorkloadGenerator("spike")
    generator.start()
    
    try:
        time.sleep(60)  # Run for 60 seconds
    except KeyboardInterrupt:
        pass
    finally:
        generator.stop()

if __name__ == "__main__":
    # Demo: run different patterns
    patterns = ["spike", "random", "steady", "wave"]
    
    for pattern in patterns:
        print(f"\n=== Testing {pattern} pattern ===")
        gen = WorkloadGenerator(pattern)
        gen.start()
        time.sleep(10)
        gen.stop()
        time.sleep(2)

