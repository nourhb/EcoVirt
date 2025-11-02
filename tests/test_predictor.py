"""Tests for workload predictor."""
import pytest
from orchestrator.predictor import WorkloadPredictor


def test_predictor_creation():
    """Test predictor initialization."""
    predictor = WorkloadPredictor()
    assert predictor is not None


def test_add_sample():
    """Test adding workload samples."""
    predictor = WorkloadPredictor()
    predictor.add_sample(50.0, 40.0)
    assert len(predictor.history) == 1


def test_predict_next():
    """Test workload prediction."""
    predictor = WorkloadPredictor()
    
    # Add some samples
    for i in range(5):
        predictor.add_sample(50.0 + i, 40.0 + i)
    
    prediction = predictor.predict_next()
    assert isinstance(prediction, float)
    assert 0 <= prediction <= 100


def test_should_migrate():
    """Test migration decision."""
    predictor = WorkloadPredictor()
    
    # Add low load samples
    for _ in range(5):
        predictor.add_sample(30.0, 25.0)
    
    should_migrate, reason = predictor.should_migrate()
    assert isinstance(should_migrate, bool)
    assert isinstance(reason, str)


def test_high_load_detection():
    """Test high load detection."""
    predictor = WorkloadPredictor()
    
    # Add high load samples
    for _ in range(5):
        predictor.add_sample(85.0, 80.0)
    
    should_migrate, reason = predictor.should_migrate(threshold=70.0)
    # Should recommend migration for high load
    assert should_migrate or reason == "high_load"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

