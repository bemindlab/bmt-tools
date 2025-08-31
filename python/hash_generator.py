#!/usr/bin/env python3
"""
Hash Generator
Generate various hash types for text or files
"""

import hashlib
import argparse
import sys
from pathlib import Path
from typing import Dict, Optional
import hmac
import base64


class HashGenerator:
    """Generate various types of hashes"""
    
    ALGORITHMS = [
        'md5', 'sha1', 'sha224', 'sha256', 'sha384', 'sha512',
        'sha3_224', 'sha3_256', 'sha3_384', 'sha3_512',
        'blake2b', 'blake2s'
    ]
    
    def hash_text(self, text: str, algorithm: str = 'sha256') -> str:
        """Hash a text string"""
        if algorithm not in self.ALGORITHMS:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        hash_obj = hashlib.new(algorithm)
        hash_obj.update(text.encode('utf-8'))
        return hash_obj.hexdigest()
    
    def hash_file(self, filepath: Path, algorithm: str = 'sha256') -> str:
        """Hash a file"""
        if algorithm not in self.ALGORITHMS:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        hash_obj = hashlib.new(algorithm)
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_obj.update(chunk)
        return hash_obj.hexdigest()
    
    def hash_all(self, text: str) -> Dict[str, str]:
        """Generate all supported hashes for text"""
        results = {}
        for algo in self.ALGORITHMS:
            try:
                results[algo] = self.hash_text(text, algo)
            except:
                results[algo] = "Not available"
        return results
    
    def hmac_hash(self, text: str, key: str, algorithm: str = 'sha256') -> str:
        """Generate HMAC hash"""
        if algorithm not in self.ALGORITHMS:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        return hmac.new(
            key.encode('utf-8'),
            text.encode('utf-8'),
            getattr(hashlib, algorithm)
        ).hexdigest()
    
    def base64_hash(self, text: str, algorithm: str = 'sha256') -> str:
        """Generate base64-encoded hash"""
        hash_bytes = hashlib.new(algorithm, text.encode('utf-8')).digest()
        return base64.b64encode(hash_bytes).decode('utf-8')
    
    def verify_hash(self, text: str, expected_hash: str) -> Optional[str]:
        """Verify which algorithm was used for a hash"""
        for algo in self.ALGORITHMS:
            try:
                if self.hash_text(text, algo) == expected_hash.lower():
                    return algo
            except:
                continue
        return None
    
    def compare_files(self, file1: Path, file2: Path, algorithm: str = 'sha256') -> bool:
        """Compare two files using hash"""
        hash1 = self.hash_file(file1, algorithm)
        hash2 = self.hash_file(file2, algorithm)
        return hash1 == hash2


def main():
    parser = argparse.ArgumentParser(description='Hash Generator - Generate various hash types')
    parser.add_argument('input', nargs='?', help='Text to hash or file path')
    parser.add_argument('-a', '--algorithm', default='sha256', 
                       choices=HashGenerator.ALGORITHMS,
                       help='Hash algorithm (default: sha256)')
    parser.add_argument('-f', '--file', action='store_true', 
                       help='Hash file instead of text')
    parser.add_argument('--all', action='store_true', 
                       help='Generate all hash types')
    parser.add_argument('--hmac', metavar='KEY', 
                       help='Generate HMAC with key')
    parser.add_argument('--base64', action='store_true', 
                       help='Output as base64')
    parser.add_argument('-v', '--verify', metavar='HASH', 
                       help='Verify hash and find algorithm')
    parser.add_argument('-c', '--compare', metavar='FILE2', 
                       help='Compare with another file')
    parser.add_argument('--upper', action='store_true', 
                       help='Output in uppercase')
    
    args = parser.parse_args()
    generator = HashGenerator()
    
    # Read input
    if not args.input:
        if args.file:
            print("Error: File path required when using -f flag")
            sys.exit(1)
        print("Enter text to hash (Ctrl+D when done):")
        text = sys.stdin.read().strip()
    else:
        if args.file or (Path(args.input).exists() and not args.verify):
            # File mode
            filepath = Path(args.input)
            if not filepath.exists():
                print(f"❌ File not found: {filepath}")
                sys.exit(1)
        else:
            text = args.input
    
    # Verify hash
    if args.verify:
        algo = generator.verify_hash(text, args.verify)
        if algo:
            print(f"✅ Hash verified! Algorithm: {algo.upper()}")
            print(f"Text: {text}")
            print(f"Hash: {args.verify}")
        else:
            print(f"❌ Hash does not match any known algorithm")
        sys.exit(0)
    
    # Compare files
    if args.compare:
        if not args.file:
            print("Error: --compare requires file mode (-f)")
            sys.exit(1)
        
        file1 = Path(args.input)
        file2 = Path(args.compare)
        
        if not file2.exists():
            print(f"❌ File not found: {file2}")
            sys.exit(1)
        
        if generator.compare_files(file1, file2, args.algorithm):
            print(f"✅ Files are identical ({args.algorithm.upper()})")
            hash_value = generator.hash_file(file1, args.algorithm)
            print(f"Hash: {hash_value}")
        else:
            print(f"❌ Files are different")
            hash1 = generator.hash_file(file1, args.algorithm)
            hash2 = generator.hash_file(file2, args.algorithm)
            print(f"File 1: {hash1}")
            print(f"File 2: {hash2}")
        sys.exit(0)
    
    # Generate hashes
    if args.all:
        if args.file:
            print(f"📁 File: {args.input}")
            print(f"Size: {Path(args.input).stat().st_size:,} bytes")
            print("\n🔐 All Hashes:")
            print("-" * 60)
            for algo in HashGenerator.ALGORITHMS:
                try:
                    hash_value = generator.hash_file(Path(args.input), algo)
                    if args.upper:
                        hash_value = hash_value.upper()
                    print(f"{algo.upper():10} {hash_value}")
                except:
                    print(f"{algo.upper():10} Not available")
        else:
            results = generator.hash_all(text)
            print(f"📝 Text: {text[:50]}..." if len(text) > 50 else f"📝 Text: {text}")
            print(f"Length: {len(text)} characters")
            print("\n🔐 All Hashes:")
            print("-" * 60)
            for algo, hash_value in results.items():
                if hash_value != "Not available" and args.upper:
                    hash_value = hash_value.upper()
                print(f"{algo.upper():10} {hash_value}")
    else:
        # Single hash
        try:
            if args.hmac:
                hash_value = generator.hmac_hash(text, args.hmac, args.algorithm)
                print(f"🔐 HMAC-{args.algorithm.upper()}")
                print(f"Key: {args.hmac}")
            elif args.base64:
                hash_value = generator.base64_hash(text, args.algorithm)
                print(f"🔐 {args.algorithm.upper()} (Base64)")
            elif args.file:
                hash_value = generator.hash_file(Path(args.input), args.algorithm)
                print(f"🔐 {args.algorithm.upper()}")
                print(f"File: {args.input}")
            else:
                hash_value = generator.hash_text(text, args.algorithm)
                print(f"🔐 {args.algorithm.upper()}")
                print(f"Text: {text[:50]}..." if len(text) > 50 else f"Text: {text}")
            
            if args.upper and not args.base64:
                hash_value = hash_value.upper()
            
            print(f"Hash: {hash_value}")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            sys.exit(1)


if __name__ == "__main__":
    main()