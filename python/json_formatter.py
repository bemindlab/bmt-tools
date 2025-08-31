#!/usr/bin/env python3
"""
JSON Formatter & Validator
Format, validate, and analyze JSON data
"""

import json
import sys
import argparse
from typing import Any, Dict, List, Union
from pathlib import Path


class JSONFormatter:
    """JSON formatting and validation utility"""
    
    def __init__(self):
        self.stats = {}
    
    def validate(self, json_string: str) -> tuple[bool, Any, str]:
        """Validate JSON string"""
        try:
            data = json.loads(json_string)
            return True, data, ""
        except json.JSONDecodeError as e:
            return False, None, str(e)
    
    def format(self, data: Any, indent: int = 2, sort_keys: bool = False) -> str:
        """Format JSON with indentation"""
        return json.dumps(data, indent=indent, sort_keys=sort_keys, ensure_ascii=False)
    
    def minify(self, data: Any) -> str:
        """Minify JSON (remove whitespace)"""
        return json.dumps(data, separators=(',', ':'), ensure_ascii=False)
    
    def analyze(self, data: Any) -> Dict[str, Any]:
        """Analyze JSON structure"""
        stats = {
            'type': type(data).__name__,
            'size_bytes': len(json.dumps(data)),
            'depth': self._get_depth(data),
            'key_count': 0,
            'array_items': 0,
            'null_count': 0,
            'string_count': 0,
            'number_count': 0,
            'bool_count': 0
        }
        
        if isinstance(data, dict):
            stats['key_count'] = len(data)
            self._count_types(data, stats)
        elif isinstance(data, list):
            stats['array_items'] = len(data)
            for item in data:
                self._count_types(item, stats)
        
        return stats
    
    def _get_depth(self, obj: Any, current_depth: int = 0) -> int:
        """Calculate maximum depth of nested structure"""
        if not isinstance(obj, (dict, list)):
            return current_depth
        
        if not obj:
            return current_depth
        
        max_depth = current_depth
        items = obj.values() if isinstance(obj, dict) else obj
        
        for item in items:
            depth = self._get_depth(item, current_depth + 1)
            max_depth = max(max_depth, depth)
        
        return max_depth
    
    def _count_types(self, obj: Any, stats: Dict[str, int]):
        """Count different data types in JSON"""
        if obj is None:
            stats['null_count'] += 1
        elif isinstance(obj, bool):
            stats['bool_count'] += 1
        elif isinstance(obj, str):
            stats['string_count'] += 1
        elif isinstance(obj, (int, float)):
            stats['number_count'] += 1
        elif isinstance(obj, dict):
            for value in obj.values():
                self._count_types(value, stats)
        elif isinstance(obj, list):
            for item in obj:
                self._count_types(item, stats)
    
    def find_keys(self, data: Any, search_key: str) -> List[Dict[str, Any]]:
        """Find all occurrences of a key in JSON"""
        results = []
        
        def search(obj: Any, path: str = ""):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    current_path = f"{path}.{key}" if path else key
                    if search_key.lower() in key.lower():
                        results.append({
                            'path': current_path,
                            'key': key,
                            'value': value
                        })
                    search(value, current_path)
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    search(item, f"{path}[{i}]")
        
        search(data)
        return results
    
    def compare(self, data1: Any, data2: Any) -> Dict[str, Any]:
        """Compare two JSON objects"""
        def get_diff(obj1, obj2, path=""):
            differences = []
            
            if type(obj1) != type(obj2):
                differences.append({
                    'path': path or 'root',
                    'type': 'type_mismatch',
                    'value1': type(obj1).__name__,
                    'value2': type(obj2).__name__
                })
                return differences
            
            if isinstance(obj1, dict):
                all_keys = set(obj1.keys()) | set(obj2.keys())
                for key in all_keys:
                    current_path = f"{path}.{key}" if path else key
                    if key not in obj1:
                        differences.append({
                            'path': current_path,
                            'type': 'missing_in_first',
                            'value': obj2[key]
                        })
                    elif key not in obj2:
                        differences.append({
                            'path': current_path,
                            'type': 'missing_in_second',
                            'value': obj1[key]
                        })
                    else:
                        differences.extend(get_diff(obj1[key], obj2[key], current_path))
            
            elif isinstance(obj1, list):
                for i in range(max(len(obj1), len(obj2))):
                    current_path = f"{path}[{i}]"
                    if i >= len(obj1):
                        differences.append({
                            'path': current_path,
                            'type': 'missing_in_first',
                            'value': obj2[i]
                        })
                    elif i >= len(obj2):
                        differences.append({
                            'path': current_path,
                            'type': 'missing_in_second',
                            'value': obj1[i]
                        })
                    else:
                        differences.extend(get_diff(obj1[i], obj2[i], current_path))
            
            elif obj1 != obj2:
                differences.append({
                    'path': path or 'root',
                    'type': 'value_mismatch',
                    'value1': obj1,
                    'value2': obj2
                })
            
            return differences
        
        return {
            'identical': False,
            'differences': get_diff(data1, data2)
        }


def main():
    parser = argparse.ArgumentParser(description='JSON Formatter & Validator')
    parser.add_argument('input', nargs='?', help='Input JSON file or string')
    parser.add_argument('-o', '--output', help='Output file')
    parser.add_argument('-i', '--indent', type=int, default=2, help='Indentation spaces')
    parser.add_argument('-m', '--minify', action='store_true', help='Minify JSON')
    parser.add_argument('-s', '--sort-keys', action='store_true', help='Sort object keys')
    parser.add_argument('-a', '--analyze', action='store_true', help='Analyze JSON structure')
    parser.add_argument('-f', '--find', help='Find keys containing text')
    parser.add_argument('-c', '--compare', help='Compare with another JSON file')
    
    args = parser.parse_args()
    
    formatter = JSONFormatter()
    
    # Read input
    if not args.input:
        print("Enter JSON (Ctrl+D when done):")
        json_string = sys.stdin.read()
    elif Path(args.input).exists():
        with open(args.input, 'r', encoding='utf-8') as f:
            json_string = f.read()
    else:
        json_string = args.input
    
    # Validate
    valid, data, error = formatter.validate(json_string)
    
    if not valid:
        print(f"❌ Invalid JSON: {error}")
        sys.exit(1)
    
    print("✅ Valid JSON")
    
    # Analyze
    if args.analyze:
        stats = formatter.analyze(data)
        print("\n📊 JSON Analysis:")
        print("-" * 40)
        for key, value in stats.items():
            print(f"{key.replace('_', ' ').title()}: {value}")
    
    # Find keys
    if args.find:
        results = formatter.find_keys(data, args.find)
        if results:
            print(f"\n🔍 Found {len(results)} matches for '{args.find}':")
            print("-" * 40)
            for result in results:
                value_str = str(result['value'])[:50]
                if len(str(result['value'])) > 50:
                    value_str += "..."
                print(f"{result['path']}: {value_str}")
        else:
            print(f"\nNo keys found matching '{args.find}'")
    
    # Compare
    if args.compare:
        with open(args.compare, 'r', encoding='utf-8') as f:
            compare_data = json.loads(f.read())
        
        comparison = formatter.compare(data, compare_data)
        if not comparison['differences']:
            print("\n✅ JSON files are identical")
        else:
            print(f"\n❌ Found {len(comparison['differences'])} differences:")
            print("-" * 40)
            for diff in comparison['differences'][:10]:  # Show first 10
                print(f"Path: {diff['path']}")
                print(f"Type: {diff['type']}")
                if 'value1' in diff and 'value2' in diff:
                    print(f"Value 1: {diff['value1']}")
                    print(f"Value 2: {diff['value2']}")
                elif 'value' in diff:
                    print(f"Value: {diff['value']}")
                print()
    
    # Format
    if args.minify:
        output = formatter.minify(data)
    else:
        output = formatter.format(data, args.indent, args.sort_keys)
    
    # Output
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(output)
        print(f"\n✅ Written to: {args.output}")
    elif not args.analyze and not args.find and not args.compare:
        print("\n📝 Formatted JSON:")
        print("-" * 40)
        print(output)


if __name__ == "__main__":
    main()