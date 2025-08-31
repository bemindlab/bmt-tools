#!/usr/bin/env python3
"""
BMT Tools - Main Entry Point
Collection of blockchain and RPC utilities
"""

import sys
import os
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def print_menu():
    """Display the main menu"""
    print("\n" + "="*50)
    print("BMT Tools - Development Utilities")
    print("="*50)
    print("\n--- General Development Tools ---")
    print("1. JSON Formatter - Format, validate, and analyze JSON")
    print("2. Hash Generator - Generate MD5, SHA, and other hashes")
    print("3. Base64 Tool - Encode/decode Base64 strings")
    print("\n--- Blockchain Tools ---")
    print("4. EVM RPC Checker - Test any EVM-compatible RPC endpoint")
    print("\n0. Exit")
    print("\n" + "="*50)


def run_json_formatter():
    """Run the JSON formatter tool"""
    print("\nJSON Formatter")
    print("-" * 30)
    
    import subprocess
    subprocess.run([sys.executable, "json_formatter.py"])


def run_hash_generator():
    """Run the hash generator tool"""
    print("\nHash Generator")
    print("-" * 30)
    
    import subprocess
    subprocess.run([sys.executable, "hash_generator.py"])


def run_base64_tool():
    """Run the Base64 tool"""
    print("\nBase64 Encoder/Decoder")
    print("-" * 30)
    
    import subprocess
    subprocess.run([sys.executable, "base64_tool.py"])


def run_evm_rpc_checker():
    """Run the EVM RPC checker tool"""
    print("\nEVM RPC Checker")
    print("-" * 30)
    
    # Get RPC URL from user
    rpc_url = input("Enter RPC URL or network name (ethereum/bsc/polygon/arbitrum/optimism/avalanche): ").strip()
    
    if not rpc_url:
        rpc_url = "https://eth.llamarpc.com"
        print(f"Using default Ethereum RPC: {rpc_url}")
    
    # Import and run the checker
    try:
        from evm_rpc_checker import EVMRPCChecker
        
        save_option = input("\nSave results to JSON file? (y/n): ").strip().lower()
        
        print("\nRunning health checks...")
        
        # Handle network names
        DEFAULT_RPCS = {
            "ethereum": "https://eth.llamarpc.com",
            "bsc": "https://bsc-dataseed.binance.org/",
            "polygon": "https://polygon-rpc.com",
            "arbitrum": "https://arb1.arbitrum.io/rpc",
            "optimism": "https://mainnet.optimism.io",
            "avalanche": "https://api.avax.network/ext/bc/C/rpc"
        }
        
        if rpc_url.lower() in DEFAULT_RPCS:
            rpc_url = DEFAULT_RPCS[rpc_url.lower()]
            print(f"Using {rpc_url}")
        
        checker = EVMRPCChecker(rpc_url)
        results = checker.run_all_checks()
        
        if save_option == 'y':
            import json
            from datetime import datetime
            filename = f"evm_rpc_check_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(filename, 'w') as f:
                json.dump(results, f, indent=2)
            print(f"\nResults saved to: {filename}")
            
    except ImportError as e:
        print(f"Error: Could not import RPC checker: {e}")
    except Exception as e:
        print(f"Error running RPC checker: {e}")


def main():
    """Main entry point"""
    print("\nWelcome to BMT Tools!")
    
    while True:
        print_menu()
        choice = input("\nSelect an option (0-4): ").strip()
        
        if choice == "1":
            run_json_formatter()
            input("\nPress Enter to continue...")
        elif choice == "2":
            run_hash_generator()
            input("\nPress Enter to continue...")
        elif choice == "3":
            run_base64_tool()
            input("\nPress Enter to continue...")
        elif choice == "4":
            run_evm_rpc_checker()
            input("\nPress Enter to continue...")
        elif choice == "0":
            print("\nGoodbye!")
            sys.exit(0)
        else:
            print("\nInvalid option. Please try again.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)