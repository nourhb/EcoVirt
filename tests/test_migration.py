"""Tests for VM migration."""
import pytest
from orchestrator.migrator import VMMigrator
from utils.logger import setup_logger

logger = setup_logger("test_migration")


def test_migrator_creation():
    """Test migrator initialization."""
    migrator = VMMigrator()
    assert migrator is not None


def test_migration_stats():
    """Test migration statistics."""
    migrator = VMMigrator()
    stats = migrator.get_migration_stats()
    
    assert isinstance(stats, dict)
    assert "total_migrations" in stats
    assert "recent_migrations" in stats


@pytest.mark.skip(reason="Requires actual OpenStack/AWS setup")
def test_migrate_to_aws():
    """Test migration to AWS."""
    migrator = VMMigrator()
    # This would require actual AWS credentials
    # success = migrator.migrate_vm("test-vm", destination="aws", source="onprem")
    # assert isinstance(success, bool)


@pytest.mark.skip(reason="Requires actual OpenStack setup")
def test_migrate_to_onprem():
    """Test migration to on-premises."""
    migrator = VMMigrator()
    # This would require actual OpenStack setup
    # success = migrator.migrate_vm("test-vm", destination="onprem", source="aws")
    # assert isinstance(success, bool)


def test_migration_history():
    """Test migration history tracking."""
    migrator = VMMigrator()
    
    # Simulate a migration
    migrator.migration_history.append({
        "vm_id": "test-vm",
        "source": "onprem",
        "destination": "aws",
        "duration": 2.5,
        "timestamp": 1234567890
    })
    
    stats = migrator.get_migration_stats()
    assert stats["total_migrations"] >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

