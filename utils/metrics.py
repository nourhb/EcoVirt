"""Metrics collection utilities."""
import psutil
import time
from typing import Dict, List
from sqlalchemy import create_engine, Column, Float, String, DateTime, Integer
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
from config.settings import DATABASE_URL
from utils.logger import setup_logger

logger = setup_logger("metrics")
Base = declarative_base()

class MetricsRecord(Base):
    """Database model for metrics."""
    __tablename__ = 'metrics'
    
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    node_name = Column(String(100))
    cpu_percent = Column(Float)
    memory_percent = Column(Float)
    pue = Column(Float)
    energy_kwh = Column(Float)
    co2_saved_kg = Column(Float)

engine = create_engine(DATABASE_URL, echo=False)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

def collect_node_metrics(node_name: str = "local") -> Dict:
    """Collect current node metrics."""
    try:
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        memory_percent = memory.percent
        
        # Estimate PUE (Power Usage Effectiveness)
        # On-prem typically 1.8, cloud 1.2
        pue = 1.8 if "onprem" in node_name.lower() else 1.2
        
        # Estimate energy (simplified: CPU load * base power)
        base_power_kw = 0.5  # 500W base
        energy_kwh = (cpu_percent / 100) * base_power_kw * (1 / 3600)  # per second
        
        metrics = {
            "node_name": node_name,
            "cpu_percent": cpu_percent,
            "memory_percent": memory_percent,
            "pue": pue,
            "energy_kwh": energy_kwh,
            "timestamp": datetime.now()
        }
        
        # Store in database
        session = Session()
        record = MetricsRecord(**metrics)
        session.add(record)
        session.commit()
        session.close()
        
        return metrics
    except Exception as e:
        logger.error(f"Error collecting metrics: {e}")
        return {}

def get_pue(node_name: str = "local") -> float:
    """Get current PUE for a node."""
    metrics = collect_node_metrics(node_name)
    return metrics.get("pue", 1.8)

def get_migration_count() -> int:
    """Get total migration count from database."""
    # This would query migration logs
    # For now, return a placeholder
    return 0

def get_recent_energy_saved(hours: int = 1) -> float:
    """Get total energy saved in recent period."""
    session = Session()
    cutoff = datetime.utcnow().timestamp() - (hours * 3600)
    # Simplified query
    session.close()
    return 0.0  # Placeholder

