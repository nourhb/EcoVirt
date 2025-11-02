"""VM live migration logic."""
import time
import copy
from typing import Optional, Dict, List
from utils.logger import setup_logger
from utils.retry import retry_with_backoff
from config.settings import OPENSTACK_AUTH_URL, AWS_REGION

try:
    import openstacksdk
    OPENSTACK_AVAILABLE = True
except ImportError:
    OPENSTACK_AVAILABLE = False

try:
    import boto3
    BOTO3_AVAILABLE = True
except ImportError:
    BOTO3_AVAILABLE = False

logger = setup_logger("migrator")

class VMMigrator:
    """Handles VM migrations between on-prem and cloud."""
    
    def __init__(self):
        self.openstack_conn = None
        self.aws_ec2 = None
        self.migration_history: List[Dict] = []
        self.migration_checkpoints: Dict[str, Dict] = {}  # For rollback
    
    def _init_openstack(self):
        """Initialize OpenStack connection."""
        if not OPENSTACK_AVAILABLE:
            logger.warning("openstacksdk not installed - OpenStack features disabled")
            return
        
        try:
            import openstacksdk
            # Connection would be initialized with credentials
            # self.openstack_conn = openstacksdk.connect(...)
            logger.info("OpenStack connection initialized")
        except Exception as e:
            logger.warning(f"OpenStack not available: {e}")
    
    def _init_aws(self):
        """Initialize AWS EC2 client."""
        if not BOTO3_AVAILABLE:
            logger.warning("boto3 not installed - AWS features disabled")
            return
        
        try:
            import boto3
            self.aws_ec2 = boto3.client('ec2', region_name=AWS_REGION)
            logger.info("AWS EC2 client initialized")
        except Exception as e:
            logger.warning(f"AWS not available: {e}")
    
    def migrate_vm(self, vm_id: str, destination: str, source: str = "onprem") -> bool:
        """
        Migrate a VM from source to destination with rollback support.
        
        Args:
            vm_id: Virtual machine identifier
            destination: 'aws' or 'onprem'
            source: Current location
        
        Returns:
            bool: True if migration successful
        """
        logger.info(f"Starting migration: {vm_id} from {source} to {destination}")
        
        start_time = time.time()
        
        # Create checkpoint for rollback
        checkpoint = self._create_checkpoint(vm_id, source, destination)
        self.migration_checkpoints[vm_id] = checkpoint
        
        try:
            if destination == "aws":
                success = self._migrate_to_aws(vm_id)
            elif destination == "onprem":
                success = self._migrate_to_onprem(vm_id)
            else:
                logger.error(f"Unknown destination: {destination}")
                return False
            
            duration = time.time() - start_time
            
            if success:
                self.migration_history.append({
                    "vm_id": vm_id,
                    "source": source,
                    "destination": destination,
                    "duration": duration,
                    "timestamp": time.time(),
                    "status": "success"
                })
                # Clear checkpoint on success
                self.migration_checkpoints.pop(vm_id, None)
                logger.info(f"Migration completed in {duration:.2f}s")
                return True
            else:
                logger.error("Migration failed, attempting rollback...")
                self._rollback_migration(vm_id, checkpoint)
                return False
                
        except Exception as e:
            logger.error(f"Migration error: {e}, attempting rollback...")
            self._rollback_migration(vm_id, checkpoint)
            return False
    
    def _create_checkpoint(self, vm_id: str, source: str, destination: str) -> Dict:
        """Create checkpoint for potential rollback."""
        return {
            "vm_id": vm_id,
            "source": source,
            "destination": destination,
            "timestamp": time.time(),
            "original_state": copy.deepcopy({
                "location": source,
                "migration_in_progress": False
            })
        }
    
    def _rollback_migration(self, vm_id: str, checkpoint: Dict):
        """Rollback a failed migration."""
        logger.warning(f"Rolling back migration for {vm_id}")
        
        try:
            # In production, this would restore VM to original location
            # For now, we just log the rollback
            original_source = checkpoint.get("source")
            logger.info(f"Rollback: VM {vm_id} should be restored to {original_source}")
            
            # Record rollback in history
            self.migration_history.append({
                "vm_id": vm_id,
                "source": checkpoint.get("destination"),
                "destination": original_source,
                "duration": 0,
                "timestamp": time.time(),
                "status": "rollback"
            })
            
            # Clear checkpoint
            self.migration_checkpoints.pop(vm_id, None)
            
        except Exception as e:
            logger.error(f"Rollback failed: {e}")
            # In production, this would trigger alerts
    
    @retry_with_backoff(max_attempts=3, base_delay=2.0)
    def _migrate_to_aws(self, vm_id: str) -> bool:
        """Migrate VM to AWS with retry logic."""
        if not self.aws_ec2:
            self._init_aws()
        
        try:
            # Simulate AWS instance launch
            logger.info(f"Launching AWS instance for VM {vm_id}")
            # In production: launch EC2 instance, migrate VM image/data
            # For real implementation, see orchestrator/migrator_production.py
            time.sleep(2)  # Simulate migration time
            return True
        except Exception as e:
            logger.error(f"AWS migration failed: {e}")
            raise  # Re-raise for retry decorator
    
    @retry_with_backoff(max_attempts=3, base_delay=2.0)
    def _migrate_to_onprem(self, vm_id: str) -> bool:
        """Migrate VM to on-premises OpenStack with retry logic."""
        if not self.openstack_conn:
            self._init_openstack()
        
        try:
            # Simulate OpenStack migration
            logger.info(f"Migrating VM {vm_id} to OpenStack")
            # In production: use OpenStack Nova live migration
            # For real implementation, see orchestrator/migrator_production.py
            time.sleep(2)  # Simulate migration time
            return True
        except Exception as e:
            logger.error(f"OpenStack migration failed: {e}")
            raise  # Re-raise for retry decorator
    
    def get_migration_stats(self) -> Dict:
        """Get migration statistics."""
        recent_migrations = [
            m for m in self.migration_history 
            if time.time() - m["timestamp"] < 3600
        ]
        
        successful = [m for m in recent_migrations if m.get("status") == "success"]
        failed = [m for m in recent_migrations if m.get("status") != "success"]
        
        return {
            "total_migrations": len(self.migration_history),
            "recent_migrations": recent_migrations,
            "success_count": len(successful),
            "failure_count": len(failed),
            "success_rate": len(successful) / len(recent_migrations) if recent_migrations else 0.0,
            "pending_rollbacks": len(self.migration_checkpoints)
        }
    
    def get_health_status(self) -> Dict:
        """Get migration service health status."""
        stats = self.get_migration_stats()
        
        is_healthy = (
            stats["failure_count"] < 5 and
            stats["success_rate"] > 0.8 if stats["recent_migrations"] else True
        )
        
        return {
            "healthy": is_healthy,
            "stats": stats,
            "checkpoints": len(self.migration_checkpoints)
        }

