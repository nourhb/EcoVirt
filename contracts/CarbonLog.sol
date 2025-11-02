// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

/**
 * @title CarbonLog
 * @dev Simple smart contract for logging carbon savings from VM migrations
 * @notice This contract stores immutable logs of energy savings on Ethereum blockchain
 */
contract CarbonLog {
    struct CarbonLogEntry {
        string hash;           // SHA256 hash of migration data
        string ipfsHash;       // IPFS hash for detailed metadata
        uint256 co2Saved;      // CO2 saved in grams (scaled by 1000)
        uint256 timestamp;      // Block timestamp
        address logger;        // Address that logged this entry
    }
    
    // Array of all logs
    CarbonLogEntry[] public logs;
    
    // Mapping from IPFS hash to log index (for quick lookup)
    mapping(string => uint256) public ipfsToLog;
    
    // Events
    event CarbonLogged(
        uint256 indexed logId,
        string hash,
        string ipfsHash,
        uint256 co2Saved,
        address indexed logger
    );
    
    /**
     * @dev Log a carbon saving event
     * @param hash SHA256 hash of migration data
     * @param ipfsHash IPFS hash where detailed metadata is stored
     * @param co2Saved CO2 saved in grams (multiply kg by 1000)
     */
    function logCarbon(
        string memory hash,
        string memory ipfsHash,
        uint256 co2Saved
    ) public returns (uint256) {
        require(bytes(hash).length > 0, "Hash cannot be empty");
        require(bytes(ipfsHash).length > 0, "IPFS hash cannot be empty");
        require(ipfsToLog[ipfsHash] == 0, "IPFS hash already exists");
        
        uint256 logId = logs.length;
        
        logs.push(CarbonLogEntry({
            hash: hash,
            ipfsHash: ipfsHash,
            co2Saved: co2Saved,
            timestamp: block.timestamp,
            logger: msg.sender
        }));
        
        ipfsToLog[ipfsHash] = logId + 1; // +1 because 0 means not found
        
        emit CarbonLogged(logId, hash, ipfsHash, co2Saved, msg.sender);
        
        return logId;
    }
    
    /**
     * @dev Get total number of logs
     * @return Total count of carbon logs
     */
    function getLogCount() public view returns (uint256) {
        return logs.length;
    }
    
    /**
     * @dev Get a specific log entry
     * @param index Index of the log entry
     * @return CarbonLogEntry struct
     */
    function getLog(uint256 index) public view returns (CarbonLogEntry memory) {
        require(index < logs.length, "Log index out of bounds");
        return logs[index];
    }
    
    /**
     * @dev Get total CO2 saved across all logs
     * @return Total CO2 saved in grams
     */
    function getTotalCO2Saved() public view returns (uint256) {
        uint256 total = 0;
        for (uint256 i = 0; i < logs.length; i++) {
            total += logs[i].co2Saved;
        }
        return total;
    }
    
    /**
     * @dev Get logs in a range (for pagination)
     * @param start Starting index
     * @param count Number of logs to retrieve
     * @return Array of CarbonLogEntry structs
     */
    function getLogsRange(uint256 start, uint256 count) 
        public 
        view 
        returns (CarbonLogEntry[] memory) 
    {
        require(start < logs.length, "Start index out of bounds");
        
        uint256 end = start + count;
        if (end > logs.length) {
            end = logs.length;
        }
        
        CarbonLogEntry[] memory result = new CarbonLogEntry[](end - start);
        for (uint256 i = start; i < end; i++) {
            result[i - start] = logs[i];
        }
        
        return result;
    }
}

