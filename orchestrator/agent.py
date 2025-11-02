"""Reinforcement Learning agent for VM orchestration."""
import os
import numpy as np
import gymnasium as gym
from gymnasium import spaces
from typing import Tuple, Dict, Optional
from utils.logger import setup_logger
from utils.metrics import collect_node_metrics, get_pue
from orchestrator.predictor import WorkloadPredictor

logger = setup_logger("rl_agent")

try:
    from stable_baselines3 import PPO
    from stable_baselines3.common.callbacks import BaseCallback
    SB3_AVAILABLE = True
except ImportError:
    logger.warning("stable-baselines3 not available - using dummy RL agent")
    SB3_AVAILABLE = False

class EcoVirtEnv(gym.Env):
    """
    Custom Gymnasium environment for EcoVirt orchestration.
    
    Actions:
        0: Stay (no migration)
        1: Migrate to cloud (AWS)
        2: Migrate to on-premises
        3: Scale down (consolidate)
    
    Observations:
        [CPU%, MEM%, Load, PUE, Migration_Count, Cost]
    """
    
    metadata = {"render_modes": ["human"]}
    
    def __init__(self):
        super().__init__()
        
        # Action space: 4 discrete actions
        self.action_space = spaces.Discrete(4)
        
        # Observation space: 6 continuous values
        self.observation_space = spaces.Box(
            low=0.0,
            high=100.0,
            shape=(6,),
            dtype=np.float32
        )
        
        self.state = None
        self.predictor = WorkloadPredictor()
        self.migration_count = 0
        self.total_cost = 0.0
        self.total_energy_saved = 0.0
        self.current_node = "onprem"  # or "cloud"
        
    def reset(self, seed: Optional[int] = None, options: Optional[dict] = None) -> Tuple[np.ndarray, Dict]:
        """Reset environment to initial state."""
        super().reset(seed=seed)
        
        # Initial state: moderate load on on-prem
        metrics = collect_node_metrics("onprem")
        cpu = metrics.get("cpu_percent", 50.0)
        mem = metrics.get("memory_percent", 40.0)
        pue = metrics.get("pue", 1.8)
        
        self.state = np.array([
            cpu,           # CPU usage %
            mem,           # Memory usage %
            50.0,          # Load factor
            pue,           # PUE
            0.0,           # Migration count
            0.0            # Cost
        ], dtype=np.float32)
        
        self.migration_count = 0
        self.total_cost = 0.0
        self.total_energy_saved = 0.0
        self.current_node = "onprem"
        
        self.predictor.add_sample(cpu, mem)
        
        return self.state, {}
    
    def step(self, action: int) -> Tuple[np.ndarray, float, bool, bool, Dict]:
        """
        Execute one step in the environment.
        
        Returns:
            observation, reward, terminated, truncated, info
        """
        metrics = collect_node_metrics(self.current_node)
        cpu = metrics.get("cpu_percent", self.state[0])
        mem = metrics.get("memory_percent", self.state[1])
        
        self.predictor.add_sample(cpu, mem)
        predicted_load = self.predictor.predict_next()
        
        # Calculate reward based on action
        reward = self._calculate_reward(action, cpu, mem, predicted_load)
        
        # Initialize pue to current state value
        pue = self.state[3] if self.state is not None else 1.8
        
        # Update state based on action
        if action == 1:  # Migrate to cloud
            if self.current_node != "cloud":
                self.migration_count += 1
                self.current_node = "cloud"
                # Migration cost
                self.total_cost += 0.10
                # Energy saved (cloud more efficient)
                energy_saved = 0.05  # kWh
                self.total_energy_saved += energy_saved
            pue = 1.2  # Cloud PUE
        
        elif action == 2:  # Migrate to on-prem
            if self.current_node != "onprem":
                self.migration_count += 1
                self.current_node = "onprem"
                self.total_cost += 0.05
            pue = 1.8  # On-prem PUE
        
        elif action == 3:  # Scale down
            # Consolidate workloads
            cpu = max(0, cpu - 20)
            mem = max(0, mem - 15)
            self.total_energy_saved += 0.02
            # Keep current PUE
            pue = metrics.get("pue", self.state[3] if self.state is not None else 1.8)
        
        else:  # Stay (action 0)
            pue = metrics.get("pue", self.state[3] if self.state is not None else 1.8)
        
        # Update state
        self.state = np.array([
            cpu,
            mem,
            predicted_load,
            pue,
            float(self.migration_count),
            self.total_cost
        ], dtype=np.float32)
        
        # Done condition (not used in continuous operation)
        terminated = False
        truncated = False
        
        info = {
            "migration_count": self.migration_count,
            "total_cost": self.total_cost,
            "energy_saved": self.total_energy_saved,
            "current_node": self.current_node
        }
        
        return self.state, reward, terminated, truncated, info
    
    def _calculate_reward(self, action: int, cpu: float, mem: float, predicted: float) -> float:
        """
        Calculate reward for an action.
        
        Reward components:
        - Energy efficiency: Lower PUE = higher reward
        - Cost efficiency: Lower cost = higher reward
        - Load balancing: Optimal load = higher reward
        - Migration penalty: Avoid unnecessary migrations
        """
        base_reward = 0.0
        
        # Energy efficiency reward
        if action == 1:  # Cloud has better PUE
            energy_reward = 10.0
        elif action == 2:  # On-prem migration
            energy_reward = -2.0
        else:
            energy_reward = 0.0
        
        # Load balancing reward (optimal around 60-70%)
        if 60 <= predicted <= 80:
            load_reward = 5.0
        elif predicted > 90:
            load_reward = -5.0  # Overloaded
        elif predicted < 30:
            load_reward = -3.0  # Underutilized
        else:
            load_reward = 2.0
        
        # Migration cost penalty
        migration_penalty = 0.0
        if action in [1, 2] and self.migration_count > 0:
            migration_penalty = -15.0  # Migration is expensive
        
        # Consolidation reward
        if action == 3 and (cpu > 80 or mem > 80):
            consolidation_reward = 8.0
        else:
            consolidation_reward = 0.0
        
        reward = energy_reward + load_reward + migration_penalty + consolidation_reward
        
        return reward
    
    def render(self):
        """Render environment state."""
        if self.state is not None:
            logger.info(
                f"State: CPU={self.state[0]:.1f}%, MEM={self.state[1]:.1f}%, "
                f"PUE={self.state[3]:.2f}, Migrations={self.migration_count}"
            )


if SB3_AVAILABLE:
    class TrainingCallback(BaseCallback):
        """Callback for training monitoring."""
        
        def __init__(self, verbose=0):
            super().__init__(verbose)
        
        def _on_step(self) -> bool:
            return True
else:
    class TrainingCallback:
        """Dummy callback when RL library is not available."""
        
        def __init__(self, verbose=0):
            pass
        
        def _on_step(self) -> bool:
            return True


def create_agent(env: EcoVirtEnv, model_path: Optional[str] = None):
    """Create or load RL agent."""
    if not SB3_AVAILABLE:
        logger.warning("Using dummy agent (stable-baselines3 not available)")
        return DummyAgent()
    
    if model_path and os.path.exists(f"{model_path}.zip"):
        logger.info(f"Loading agent from {model_path}")
        return PPO.load(model_path, env=env)
    else:
        logger.info("Creating new PPO agent")
        return PPO("MlpPolicy", env, verbose=1, learning_rate=3e-4, n_steps=2048)


class DummyAgent:
    """Dummy agent when RL library is not available."""
    
    def __init__(self):
        self.env = None
    
    def predict(self, observation, deterministic=False):
        """Simple rule-based prediction."""
        cpu = observation[0]
        
        # Simple rules
        if cpu > 85:
            action = 1  # Migrate to cloud
        elif cpu < 25:
            action = 3  # Scale down
        else:
            action = 0  # Stay
        
        return action, None
    
    def learn(self, total_timesteps):
        """No-op for dummy agent."""
        pass
    
    def save(self, path):
        """No-op for dummy agent."""
        pass

