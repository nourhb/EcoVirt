"""Health check utilities."""
from typing import Dict, List
from utils.logger import setup_logger
from orchestrator.migrator import VMMigrator
from orchestrator.carbon_tracker import CarbonTracker
from utils.metrics import engine, Session

logger = setup_logger("health_check")

class HealthChecker:
    """System health checker."""
    
    def __init__(self):
        self.migrator = VMMigrator()
        self.carbon_tracker = CarbonTracker()
    
    def check_all(self) -> Dict:
        """Perform all health checks."""
        checks = {
            "database": self.check_database(),
            "migration_service": self.check_migration_service(),
            "carbon_tracker": self.check_carbon_tracker(),
            "overall": True
        }
        
        checks["overall"] = all([
            checks["database"]["healthy"],
            checks["migration_service"]["healthy"],
            checks["carbon_tracker"]["healthy"]
        ])
        
        return checks
    
    def check_database(self) -> Dict:
        """Check database connectivity."""
        try:
            from sqlalchemy import text
            session = Session()
            # Simple query to test connection
            session.execute(text("SELECT 1"))
            session.close()
            return {"healthy": True, "message": "Database accessible"}
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return {"healthy": False, "message": str(e)}
    
    def check_migration_service(self) -> Dict:
        """Check migration service health."""
        try:
            health = self.migrator.get_health_status()
            return {
                "healthy": health["healthy"],
                "message": "Migration service operational",
                "details": health
            }
        except Exception as e:
            logger.error(f"Migration service health check failed: {e}")
            return {"healthy": False, "message": str(e)}
    
    def check_carbon_tracker(self) -> Dict:
        """Check carbon tracker health."""
        try:
            # Simple test
            result = self.carbon_tracker.get_total_co2_saved()
            return {
                "healthy": True,
                "message": "Carbon tracker operational",
                "total_co2_saved": result
            }
        except Exception as e:
            logger.error(f"Carbon tracker health check failed: {e}")
            return {"healthy": False, "message": str(e)}

def health_check_endpoint() -> Dict:
    """Health check endpoint for monitoring."""
    checker = HealthChecker()
    return checker.check_all()

