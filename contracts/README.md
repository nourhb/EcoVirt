# Smart Contracts

## CarbonLog.sol

Simple smart contract for logging carbon savings on Ethereum blockchain.

### Deployment

1. **Install dependencies**:
   ```bash
   npm install -g truffle
   npm install @openzeppelin/contracts
   ```

2. **Compile**:
   ```bash
   truffle compile
   ```

3. **Deploy to Sepolia testnet**:
   ```bash
   truffle migrate --network sepolia
   ```

4. **Update configuration**:
   - Copy contract address to `.env`: `CONTRACT_ADDRESS=0x...`
   - Ensure `PRIVATE_KEY` is set in `.env`

### Usage

The contract provides:
- Immutable logging of carbon savings
- IPFS hash storage for detailed metadata
- Total CO2 saved calculation
- Event emission for indexing

### Example Interaction

```python
from web3 import Web3
from orchestrator.carbon_tracker import CarbonTracker

tracker = CarbonTracker()
result = tracker.log_migration(
    vm_id="vm-001",
    energy_saved_kwh=0.5,
    from_node="onprem",
    to_node="aws"
)
```

### Verification

Verify contract on Etherscan:
```bash
truffle run verify CarbonLog --network sepolia
```

