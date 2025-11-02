"""Logging utilities for EcoVirt."""
import logging
import sys
from config.settings import LOG_LEVEL

def setup_logger(name: str = "ecovirt") -> logging.Logger:
    """Set up a logger with standard formatting."""
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, LOG_LEVEL))
    
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    
    return logger

