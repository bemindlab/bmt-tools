# EVM RPC Checker

A comprehensive health check tool for any EVM-compatible RPC endpoints including Ethereum, BSC, Polygon, Arbitrum, Optimism, Avalanche, and more.

## Features

- **Multi-Chain Support** - Works with any EVM-compatible blockchain
- **Connection Testing** - Verifies RPC endpoint accessibility and response time
- **Chain Identification** - Automatically identifies the network (Ethereum, BSC, Polygon, etc.)
- **Block Information** - Current block height, sync status, and latest block details
- **Gas Monitoring** - Current gas prices with EIP-1559 support detection
- **Network Health** - Peer count, protocol version, and network metrics
- **Performance Testing** - Measures RPC response times
- **Contract Interaction** - Tests ability to read contract code
- **Balance Queries** - Check balances of any address
- **Comprehensive Reporting** - 14 different health checks with detailed metrics

## Installation

Requires Python 3.6+ and web3.py:

```bash
pip install web3
```

## Usage

### Interactive Mode

```bash
python3 main.py
```

### Command Line

```bash
# Test with network name
python3 evm-rpc-checker.py ethereum
python3 evm-rpc-checker.py bsc
python3 evm-rpc-checker.py polygon
python3 evm-rpc-checker.py arbitrum
python3 evm-rpc-checker.py optimism
python3 evm-rpc-checker.py avalanche

# Test with custom RPC URL
python3 evm-rpc-checker.py https://your-rpc-endpoint.com

# Save results to JSON
python3 evm-rpc-checker.py ethereum --save
```

### Supported Networks

Pre-configured endpoints for major EVM chains:
- **Ethereum**: Mainnet
- **BSC**: Binance Smart Chain
- **Polygon**: Matic Network
- **Arbitrum**: Layer 2
- **Optimism**: Layer 2
- **Avalanche**: C-Chain

## Health Checks Performed

1. **Connection Status** - RPC connectivity and client version
2. **Chain ID** - Network identification
3. **Network Version** - Network ID verification
4. **Protocol Version** - Ethereum protocol version
5. **Block Number** - Current blockchain height
6. **Syncing Status** - Node synchronization state
7. **Gas Price** - Current gas prices (legacy and EIP-1559)
8. **Latest Block** - Detailed block information
9. **Peer Count** - Connected network peers
10. **Node Accounts** - Available accounts (if any)
11. **Mining/Validator Status** - Mining or validation status
12. **Balance Check** - Test balance queries
13. **Contract Code Access** - Ability to read smart contracts
14. **Performance Test** - RPC response time measurement

## Output

The tool provides:
- Individual test results with pass/fail status
- Detailed metrics for each check
- Network identification
- Overall health score (0-100%)
- Health status indicator:
  - 🟢 HEALTHY (≥95%)
  - 🟡 MOSTLY HEALTHY (80-94%)
  - 🟠 DEGRADED (60-79%)
  - 🔴 UNHEALTHY (<60%)

## Sample Output

```
============================================================
EVM RPC Health Check
Endpoint: https://eth.llamarpc.com
Timestamp: 2025-08-31T12:00:00
============================================================

✅ Connection Status
   connected: True
   response_time: 0.123s
   client_version: Geth/v1.10.26

✅ Chain ID
   chain_id: 1
   chain_name: Ethereum Mainnet
   hex_value: 0x1

[... additional checks ...]

============================================================
Summary: 13/14 checks passed
Network: Ethereum Mainnet
Health Score: 92.9% - 🟡 MOSTLY HEALTHY
============================================================
```

## Requirements

- Python 3.6+
- web3.py library

## License

MIT