"""Tests for RL agent."""
import pytest
import numpy as np
from orchestrator.agent import EcoVirtEnv, DummyAgent


def test_env_creation():
    """Test environment creation."""
    env = EcoVirtEnv()
    assert env is not None
    assert env.action_space.n == 4
    assert env.observation_space.shape == (6,)


def test_env_reset():
    """Test environment reset."""
    env = EcoVirtEnv()
    state, info = env.reset()
    
    assert state is not None
    assert isinstance(state, np.ndarray)
    assert state.shape == (6,)
    assert all(0 <= x <= 100 for x in state)


def test_env_step():
    """Test environment step."""
    env = EcoVirtEnv()
    state, _ = env.reset()
    
    action = 0  # Stay
    next_state, reward, terminated, truncated, info = env.step(action)
    
    assert next_state is not None
    assert isinstance(reward, float)
    assert isinstance(terminated, bool)
    assert isinstance(truncated, bool)
    assert isinstance(info, dict)


def test_reward_calculation():
    """Test reward calculation."""
    env = EcoVirtEnv()
    env.reset()
    
    # Test different actions
    actions = [0, 1, 2, 3]
    rewards = []
    
    for action in actions:
        _, reward, _, _, _ = env.step(action)
        rewards.append(reward)
        env.reset()
    
    # All rewards should be numeric
    assert all(isinstance(r, float) for r in rewards)


def test_dummy_agent():
    """Test dummy agent when RL library unavailable."""
    env = EcoVirtEnv()
    env.reset()
    
    agent = DummyAgent()
    action, _ = agent.predict(np.array([50.0, 40.0, 60.0, 1.8, 0.0, 0.0]))
    
    assert action in [0, 1, 2, 3]


def test_migration_reward():
    """Test that migration actions have appropriate rewards."""
    env = EcoVirtEnv()
    state, _ = env.reset()
    
    # Migrate to cloud should give positive reward
    _, reward_cloud, _, _, _ = env.step(1)
    
    env.reset()
    # Stay should give different reward
    _, reward_stay, _, _, _ = env.step(0)
    
    # Rewards should be different
    assert reward_cloud != reward_stay


def test_high_load_migration():
    """Test migration behavior under high load."""
    env = EcoVirtEnv()
    state, _ = env.reset()
    
    # Simulate high load
    env.state = np.array([90.0, 85.0, 95.0, 1.8, 0.0, 0.0], dtype=np.float32)
    
    # Migrate to cloud
    _, reward, _, _, info = env.step(1)
    
    assert info['migration_count'] > 0
    assert info['current_node'] == 'cloud'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

