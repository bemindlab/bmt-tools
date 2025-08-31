#!/usr/bin/env python3
"""
EVM RPC Checker
Comprehensive health check tool for any EVM-compatible RPC endpoints
Supports Ethereum, BSC, Polygon, Arbitrum, Optimism, Avalanche, and other EVM chains
"""

import json
import time
import sys
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
from web3 import Web3
from web3.exceptions import BlockNotFound, TransactionNotFound
from web3.middleware import geth_poa_middleware


class EVMRPCChecker:
    """EVM RPC health checker for any EVM-compatible blockchain"""
    
    # Known chain IDs and names
    CHAIN_NAMES = {
        1: "Ethereum Mainnet",
        3: "Ropsten Testnet",
        4: "Rinkeby Testnet",
        5: "Goerli Testnet",
        10: "Optimism",
        56: "BSC Mainnet",
        97: "BSC Testnet",
        137: "Polygon Mainnet",
        250: "Fantom Opera",
        42161: "Arbitrum One",
        43114: "Avalanche C-Chain",
        80001: "Polygon Mumbai",
        421611: "Arbitrum Rinkeby",
        11155111: "Sepolia Testnet",
        8453: "Base",
        84531: "Base Goerli",
        324: "zkSync Era",
        1101: "Polygon zkEVM",
        59144: "Linea",
        534352: "Scroll",
        5000: "Mantle",
    }
    
    def __init__(self, rpc_url: str, timeout: int = 10):
        """Initialize the EVM RPC checker
        
        Args:
            rpc_url: The RPC endpoint URL
            timeout: Request timeout in seconds
        """
        self.rpc_url = rpc_url
        self.timeout = timeout
        self.w3 = Web3(Web3.HTTPProvider(rpc_url, request_kwargs={'timeout': timeout}))
        
        # Add POA middleware for chains like BSC, Polygon
        self.w3.middleware_onion.inject(geth_poa_middleware, layer=0)
        
        self.results = {}
        self.chain_id = None
        self.chain_name = None
        
    def check_connection(self) -> Dict[str, Any]:
        """Check basic RPC connectivity"""
        start_time = time.time()
        
        try:
            is_connected = self.w3.is_connected()
            elapsed = time.time() - start_time
            
            if is_connected:
                # Get client version
                try:
                    client_version = self.w3.client_version
                except:
                    client_version = "Unknown"
                
                return {
                    "test": "Connection Status",
                    "success": True,
                    "connected": True,
                    "response_time": f"{elapsed:.3f}s",
                    "client_version": client_version
                }
            else:
                return {
                    "test": "Connection Status",
                    "success": False,
                    "connected": False,
                    "error": "Failed to connect to RPC endpoint"
                }
                
        except Exception as e:
            return {
                "test": "Connection Status",
                "success": False,
                "error": str(e)
            }
    
    def check_chain_id(self) -> Dict[str, Any]:
        """Check chain ID and identify the network"""
        try:
            chain_id = self.w3.eth.chain_id
            self.chain_id = chain_id
            self.chain_name = self.CHAIN_NAMES.get(chain_id, f"Unknown Chain (ID: {chain_id})")
            
            return {
                "test": "Chain ID",
                "success": True,
                "chain_id": chain_id,
                "chain_name": self.chain_name,
                "hex_value": hex(chain_id)
            }
        except Exception as e:
            return {
                "test": "Chain ID",
                "success": False,
                "error": str(e)
            }
    
    def check_block_number(self) -> Dict[str, Any]:
        """Check current block number"""
        try:
            block_number = self.w3.eth.block_number
            
            return {
                "test": "Block Number",
                "success": True,
                "block_number": block_number,
                "hex_value": hex(block_number)
            }
        except Exception as e:
            return {
                "test": "Block Number",
                "success": False,
                "error": str(e)
            }
    
    def check_syncing_status(self) -> Dict[str, Any]:
        """Check if node is syncing"""
        try:
            syncing = self.w3.eth.syncing
            
            if syncing is False:
                return {
                    "test": "Syncing Status",
                    "success": True,
                    "is_syncing": False,
                    "status": "Fully synced"
                }
            else:
                return {
                    "test": "Syncing Status",
                    "success": True,
                    "is_syncing": True,
                    "current_block": syncing.get('currentBlock', 0),
                    "highest_block": syncing.get('highestBlock', 0),
                    "starting_block": syncing.get('startingBlock', 0),
                    "known_states": syncing.get('knownStates', 0),
                    "pulled_states": syncing.get('pulledStates', 0)
                }
        except Exception as e:
            return {
                "test": "Syncing Status",
                "success": False,
                "error": str(e)
            }
    
    def check_gas_price(self) -> Dict[str, Any]:
        """Check current gas price"""
        try:
            gas_price_wei = self.w3.eth.gas_price
            gas_price_gwei = self.w3.from_wei(gas_price_wei, 'gwei')
            
            # Get max priority fee if EIP-1559 is supported
            try:
                max_priority_fee = self.w3.eth.max_priority_fee
                max_priority_fee_gwei = self.w3.from_wei(max_priority_fee, 'gwei')
                eip1559_support = True
            except:
                max_priority_fee_gwei = None
                eip1559_support = False
            
            result = {
                "test": "Gas Price",
                "success": True,
                "gas_price_wei": gas_price_wei,
                "gas_price_gwei": float(gas_price_gwei),
                "eip1559_supported": eip1559_support
            }
            
            if max_priority_fee_gwei is not None:
                result["max_priority_fee_gwei"] = float(max_priority_fee_gwei)
            
            return result
            
        except Exception as e:
            return {
                "test": "Gas Price",
                "success": False,
                "error": str(e)
            }
    
    def check_latest_block(self) -> Dict[str, Any]:
        """Get latest block details"""
        try:
            block = self.w3.eth.get_block('latest')
            
            # Calculate block age
            block_time = datetime.fromtimestamp(block['timestamp'])
            age = (datetime.now() - block_time).total_seconds()
            
            # Get base fee if available (EIP-1559)
            base_fee_gwei = None
            if 'baseFeePerGas' in block:
                base_fee_gwei = float(self.w3.from_wei(block['baseFeePerGas'], 'gwei'))
            
            return {
                "test": "Latest Block",
                "success": True,
                "block_number": block['number'],
                "block_hash": block['hash'].hex() if block['hash'] else None,
                "timestamp": block_time.isoformat(),
                "age_seconds": f"{age:.1f}",
                "transactions": len(block['transactions']),
                "gas_used": block['gasUsed'],
                "gas_limit": block['gasLimit'],
                "miner": block.get('miner', 'N/A'),
                "difficulty": block.get('difficulty', 0),
                "total_difficulty": str(block.get('totalDifficulty', 0)),
                "size": block['size'],
                "base_fee_gwei": base_fee_gwei
            }
        except Exception as e:
            return {
                "test": "Latest Block",
                "success": False,
                "error": str(e)
            }
    
    def check_peer_count(self) -> Dict[str, Any]:
        """Check peer count"""
        try:
            peer_count = self.w3.net.peer_count
            
            return {
                "test": "Peer Count",
                "success": True,
                "peer_count": peer_count,
                "status": "Good" if peer_count > 0 else "No peers connected"
            }
        except Exception as e:
            # Some providers don't support net_peerCount
            return {
                "test": "Peer Count",
                "success": False,
                "error": f"Not supported by this provider: {str(e)}"
            }
    
    def check_network_version(self) -> Dict[str, Any]:
        """Check network version"""
        try:
            network_id = self.w3.net.version
            
            return {
                "test": "Network Version",
                "success": True,
                "network_id": network_id
            }
        except Exception as e:
            return {
                "test": "Network Version",
                "success": False,
                "error": str(e)
            }
    
    def check_protocol_version(self) -> Dict[str, Any]:
        """Check Ethereum protocol version"""
        try:
            protocol_version = self.w3.eth.protocol_version
            
            return {
                "test": "Protocol Version",
                "success": True,
                "protocol_version": protocol_version
            }
        except Exception as e:
            return {
                "test": "Protocol Version",
                "success": False,
                "error": f"Not supported: {str(e)}"
            }
    
    def check_accounts(self) -> Dict[str, Any]:
        """Check available accounts"""
        try:
            accounts = self.w3.eth.accounts
            
            return {
                "test": "Node Accounts",
                "success": True,
                "account_count": len(accounts),
                "accounts": accounts[:5] if accounts else []  # Show first 5 accounts
            }
        except Exception as e:
            return {
                "test": "Node Accounts",
                "success": True,  # Not critical if accounts aren't available
                "account_count": 0,
                "note": "No accounts available (expected for public RPC)"
            }
    
    def check_mining_status(self) -> Dict[str, Any]:
        """Check mining/validating status"""
        try:
            # Check if mining (for PoW chains)
            is_mining = self.w3.eth.mining
            
            # Try to get hashrate for PoW chains
            try:
                hashrate = self.w3.eth.hashrate
            except:
                hashrate = 0
            
            return {
                "test": "Mining/Validator Status",
                "success": True,
                "is_mining": is_mining,
                "hashrate": hashrate
            }
        except Exception as e:
            return {
                "test": "Mining/Validator Status",
                "success": True,  # Not critical
                "note": "Mining status not applicable or not supported"
            }
    
    def check_balance(self, address: str = None) -> Dict[str, Any]:
        """Check balance of an address"""
        # Use a well-known address if none provided
        if not address:
            # Use Ethereum Foundation address
            address = "0xde0B295669a9FD93d5F28D9Ec85E40f4cb697BAe"
        
        try:
            # Validate address
            if not self.w3.is_address(address):
                return {
                    "test": "Balance Check",
                    "success": False,
                    "error": "Invalid address format"
                }
            
            # Get checksum address
            checksum_address = self.w3.to_checksum_address(address)
            
            # Get balance
            balance_wei = self.w3.eth.get_balance(checksum_address)
            balance_ether = self.w3.from_wei(balance_wei, 'ether')
            
            return {
                "test": "Balance Check",
                "success": True,
                "address": checksum_address,
                "balance_wei": balance_wei,
                "balance_ether": float(balance_ether),
                "balance_formatted": f"{balance_ether:.6f}"
            }
        except Exception as e:
            return {
                "test": "Balance Check",
                "success": False,
                "error": str(e)
            }
    
    def check_code_at_address(self) -> Dict[str, Any]:
        """Check if we can read contract code"""
        # Use a well-known contract address (USDT on Ethereum)
        contract_address = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
        
        try:
            code = self.w3.eth.get_code(contract_address)
            has_code = len(code) > 0
            
            return {
                "test": "Contract Code Access",
                "success": True,
                "can_read_contracts": True,
                "sample_contract": contract_address,
                "has_code": has_code,
                "code_size": len(code)
            }
        except Exception as e:
            return {
                "test": "Contract Code Access",
                "success": False,
                "error": str(e)
            }
    
    def estimate_performance(self) -> Dict[str, Any]:
        """Estimate RPC performance with multiple calls"""
        try:
            start_time = time.time()
            
            # Make 5 quick calls
            for _ in range(5):
                _ = self.w3.eth.block_number
            
            elapsed = time.time() - start_time
            avg_response = elapsed / 5
            
            return {
                "test": "Performance Test",
                "success": True,
                "total_time": f"{elapsed:.3f}s",
                "avg_response_time": f"{avg_response:.3f}s",
                "calls_made": 5
            }
        except Exception as e:
            return {
                "test": "Performance Test",
                "success": False,
                "error": str(e)
            }
    
    def run_all_checks(self) -> Dict[str, Any]:
        """Run all health checks"""
        print(f"\n{'='*60}")
        print(f"EVM RPC Health Check")
        print(f"Endpoint: {self.rpc_url}")
        print(f"Timestamp: {datetime.now().isoformat()}")
        print(f"{'='*60}\n")
        
        # Define all checks
        checks = [
            self.check_connection(),
            self.check_chain_id(),
            self.check_network_version(),
            self.check_protocol_version(),
            self.check_block_number(),
            self.check_syncing_status(),
            self.check_gas_price(),
            self.check_latest_block(),
            self.check_peer_count(),
            self.check_accounts(),
            self.check_mining_status(),
            self.check_balance(),
            self.check_code_at_address(),
            self.estimate_performance()
        ]
        
        total_checks = len(checks)
        passed_checks = sum(1 for check in checks if check.get("success", False))
        
        # Print results
        for check in checks:
            status = "✅" if check.get("success") else "❌"
            print(f"{status} {check['test']}")
            
            # Print details
            for key, value in check.items():
                if key not in ["test", "success", "error"]:
                    # Format large numbers
                    if isinstance(value, (int, float)) and key in ['balance_wei', 'gas_used', 'gas_limit', 'difficulty']:
                        if value > 1e9:
                            print(f"   {key}: {value:,.0f}")
                        else:
                            print(f"   {key}: {value}")
                    else:
                        print(f"   {key}: {value}")
            
            if check.get("error"):
                print(f"   ⚠️  Error: {check['error']}")
            
            print()
        
        # Summary
        print(f"{'='*60}")
        print(f"Summary: {passed_checks}/{total_checks} checks passed")
        
        health_score = (passed_checks / total_checks) * 100
        
        if health_score >= 95:
            status = "🟢 HEALTHY"
        elif health_score >= 80:
            status = "🟡 MOSTLY HEALTHY"
        elif health_score >= 60:
            status = "🟠 DEGRADED"
        else:
            status = "🔴 UNHEALTHY"
        
        if self.chain_name:
            print(f"Network: {self.chain_name}")
        
        print(f"Health Score: {health_score:.1f}% - {status}")
        print(f"{'='*60}\n")
        
        return {
            "url": self.rpc_url,
            "timestamp": datetime.now().isoformat(),
            "chain_id": self.chain_id,
            "chain_name": self.chain_name,
            "checks": checks,
            "summary": {
                "total_checks": total_checks,
                "passed_checks": passed_checks,
                "health_score": health_score,
                "status": status
            }
        }


def main():
    """Main entry point"""
    # Default RPC URLs for different networks
    DEFAULT_RPCS = {
        "ethereum": "https://eth.llamarpc.com",
        "bsc": "https://bsc-dataseed.binance.org/",
        "polygon": "https://polygon-rpc.com",
        "arbitrum": "https://arb1.arbitrum.io/rpc",
        "optimism": "https://mainnet.optimism.io",
        "avalanche": "https://api.avax.network/ext/bc/C/rpc"
    }
    
    # Parse arguments
    if len(sys.argv) > 1:
        rpc_url = sys.argv[1]
        
        # Check if it's a network name
        if rpc_url.lower() in DEFAULT_RPCS:
            rpc_url = DEFAULT_RPCS[rpc_url.lower()]
            print(f"Using {sys.argv[1]} RPC: {rpc_url}")
    else:
        # Default to Ethereum
        rpc_url = DEFAULT_RPCS["ethereum"]
        print(f"No RPC URL provided. Using default Ethereum RPC: {rpc_url}")
        print(f"Usage: {sys.argv[0]} <RPC_URL or network_name>")
        print(f"Available networks: {', '.join(DEFAULT_RPCS.keys())}")
        print()
    
    try:
        # Create checker and run tests
        checker = EVMRPCChecker(rpc_url)
        results = checker.run_all_checks()
        
        # Save results if requested
        if len(sys.argv) > 2 and sys.argv[2] == "--save":
            filename = f"evm_rpc_check_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"Results saved to: {filename}")
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()