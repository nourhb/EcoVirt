"""Blockchain-based carbon tracking with IPFS."""
import json
import hashlib
import time
from typing import Dict, Optional
from utils.logger import setup_logger
from config.settings import ETHEREUM_RPC_URL, CONTRACT_ADDRESS, PRIVATE_KEY, IPFS_API_URL

logger = setup_logger("carbon_tracker")

try:
    from web3 import Web3
    import ipfshttpclient
    WEB3_AVAILABLE = True
except ImportError:
    logger.warning("web3 or ipfshttpclient not available - blockchain features disabled")
    WEB3_AVAILABLE = False

class CarbonTracker:
    """Tracks carbon savings using blockchain and IPFS."""
    
    def __init__(self):
        self.w3 = None
        self.ipfs_client = None
        self.contract = None
        self.account = None
        
        if WEB3_AVAILABLE:
            self._initialize()
    
    def _initialize(self):
        """Initialize blockchain and IPFS connections."""
        try:
            # Initialize Web3
            self.w3 = Web3(Web3.HTTPProvider(ETHEREUM_RPC_URL))
            
            if self.w3.is_connected():
                logger.info("Connected to Ethereum network")
                
                # Set up account if private key provided
                if PRIVATE_KEY:
                    self.account = self.w3.eth.account.from_key(PRIVATE_KEY)
                    self.w3.eth.default_account = self.account.address
                    logger.info(f"Account set: {self.account.address}")
                else:
                    logger.warning("No private key provided - blockchain writes disabled")
            else:
                logger.warning("Could not connect to Ethereum network")
        
        except Exception as e:
            logger.warning(f"Ethereum connection failed: {e}")
        
        try:
            # Initialize IPFS client
            self.ipfs_client = ipfshttpclient.connect(IPFS_API_URL)
            logger.info("Connected to IPFS")
        except Exception as e:
            logger.warning(f"IPFS connection failed: {e}")
    
    def log_migration(
        self,
        vm_id: str,
        energy_saved_kwh: float,
        from_node: str,
        to_node: str,
        co2_saved_kg: Optional[float] = None
    ) -> Optional[Dict]:
        """
        Log a migration event to blockchain with IPFS metadata.
        
        Args:
            vm_id: Virtual machine identifier
            energy_saved_kwh: Energy saved in kWh
            from_node: Source node
            to_node: Destination node
            co2_saved_kg: CO2 saved (calculated if None)
        
        Returns:
            Transaction hash or None if failed
        """
        if not co2_saved_kg:
            co2_saved_kg = energy_saved_kwh * 0.5  # 0.5 kg CO2 per kWh
        
        # Create metadata
        data = {
            "vm_id": vm_id,
            "energy_saved_kwh": energy_saved_kwh,
            "co2_saved_kg": co2_saved_kg,
            "from_node": from_node,
            "to_node": to_node,
            "timestamp": int(time.time()),
            "migration_path": f"{from_node}->{to_node}"
        }
        
        # Create hash
        data_json = json.dumps(data, sort_keys=True)
        data_hash = hashlib.sha256(data_json.encode()).hexdigest()
        
        # Store to IPFS
        ipfs_hash = None
        if self.ipfs_client:
            try:
                result = self.ipfs_client.add_json(data)
                ipfs_hash = result
                logger.info(f"Data stored to IPFS: {ipfs_hash}")
            except Exception as e:
                logger.error(f"IPFS storage failed: {e}")
        else:
            logger.warning("IPFS not available - storing locally only")
        
        # Store to blockchain (if contract available)
        tx_hash = None
        if self.w3 and self.w3.is_connected() and CONTRACT_ADDRESS:
            try:
                # Simplified contract interaction
                # In production, you'd have a proper contract ABI
                logger.info(f"Would log to blockchain: hash={data_hash}, ipfs={ipfs_hash}")
                # tx_hash = contract.functions.logCarbon(...).transact()
            except Exception as e:
                logger.error(f"Blockchain write failed: {e}")
        
        result = {
            "hash": data_hash,
            "ipfs_hash": ipfs_hash,
            "tx_hash": tx_hash,
            "data": data
        }
        
        logger.info(f"Carbon log created: {vm_id} saved {co2_saved_kg:.3f} kg CO2")
        return result
    
    def get_recent_logs(self, limit: int = 10) -> list:
        """Get recent carbon logs."""
        # In production, query blockchain/IPFS
        # For now, return empty list
        return []
    
    def get_total_co2_saved(self) -> float:
        """Get total CO2 saved across all migrations."""
        # In production, aggregate from blockchain
        return 0.0

