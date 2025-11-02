"""Workload prediction using time series analysis."""
import numpy as np
from typing import List, Tuple
from utils.logger import setup_logger

logger = setup_logger("predictor")

class WorkloadPredictor:
    """Predicts future workload based on historical patterns."""
    
    def __init__(self, window_size: int = 10):
        self.window_size = window_size
        self.history: List[float] = []
    
    def add_sample(self, cpu_usage: float, memory_usage: float):
        """Add a workload sample."""
        combined = (cpu_usage + memory_usage) / 2
        self.history.append(combined)
        if len(self.history) > self.window_size:
            self.history.pop(0)
    
    def predict_next(self) -> float:
        """Predict next workload value using moving average."""
        if len(self.history) < 3:
            return 50.0  # Default
        
        # Simple moving average with trend
        recent = self.history[-3:]
        trend = recent[-1] - recent[0]
        
        prediction = recent[-1] + trend
        return max(0, min(100, prediction))
    
    def should_migrate(self, threshold: float = 70.0) -> Tuple[bool, str]:
        """Determine if migration is needed based on prediction."""
        if len(self.history) < 5:
            return False, "insufficient_data"
        
        predicted = self.predict_next()
        current = self.history[-1]
        
        if predicted > threshold and current > 60:
            return True, "high_load"
        elif predicted < 30 and current < 40:
            return True, "low_load_consolidate"
        
        return False, "stable"

