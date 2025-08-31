#!/usr/bin/env python3
"""
Base64 Encoder/Decoder
Encode and decode Base64 strings with various options
"""

import base64
import argparse
import sys
from pathlib import Path
from typing import Optional
import urllib.parse


class Base64Tool:
    """Base64 encoding and decoding utilities"""
    
    def encode_text(self, text: str, urlsafe: bool = False) -> str:
        """Encode text to base64"""
        text_bytes = text.encode('utf-8')
        if urlsafe:
            return base64.urlsafe_b64encode(text_bytes).decode('utf-8')
        return base64.b64encode(text_bytes).decode('utf-8')
    
    def decode_text(self, encoded: str, urlsafe: bool = False) -> str:
        """Decode base64 to text"""
        # Remove whitespace and newlines
        encoded = encoded.strip().replace('\n', '').replace('\r', '').replace(' ', '')
        
        # Add padding if needed
        padding = 4 - (len(encoded) % 4)
        if padding != 4:
            encoded += '=' * padding
        
        try:
            if urlsafe:
                decoded_bytes = base64.urlsafe_b64decode(encoded)
            else:
                decoded_bytes = base64.b64decode(encoded)
            return decoded_bytes.decode('utf-8')
        except Exception as e:
            # Try the opposite mode
            try:
                if not urlsafe:
                    decoded_bytes = base64.urlsafe_b64decode(encoded)
                else:
                    decoded_bytes = base64.b64decode(encoded)
                return decoded_bytes.decode('utf-8')
            except:
                raise e
    
    def encode_file(self, filepath: Path, urlsafe: bool = False) -> str:
        """Encode file to base64"""
        with open(filepath, 'rb') as f:
            file_bytes = f.read()
        
        if urlsafe:
            return base64.urlsafe_b64encode(file_bytes).decode('utf-8')
        return base64.b64encode(file_bytes).decode('utf-8')
    
    def decode_file(self, encoded: str, output_path: Path, urlsafe: bool = False):
        """Decode base64 to file"""
        encoded = encoded.strip().replace('\n', '').replace('\r', '').replace(' ', '')
        
        # Add padding if needed
        padding = 4 - (len(encoded) % 4)
        if padding != 4:
            encoded += '=' * padding
        
        if urlsafe:
            decoded_bytes = base64.urlsafe_b64decode(encoded)
        else:
            decoded_bytes = base64.b64decode(encoded)
        
        with open(output_path, 'wb') as f:
            f.write(decoded_bytes)
    
    def encode_url(self, url: str) -> str:
        """URL-encode a string"""
        return urllib.parse.quote(url, safe='')
    
    def decode_url(self, encoded: str) -> str:
        """URL-decode a string"""
        return urllib.parse.unquote(encoded)
    
    def is_base64(self, text: str) -> bool:
        """Check if string is valid base64"""
        try:
            # Remove whitespace
            text = text.strip().replace('\n', '').replace('\r', '').replace(' ', '')
            
            # Check if it contains only base64 characters
            import re
            if not re.match(r'^[A-Za-z0-9+/\-_]*={0,2}$', text):
                return False
            
            # Try to decode
            base64.b64decode(text + '=' * (4 - len(text) % 4))
            return True
        except:
            return False
    
    def encode_data_uri(self, filepath: Path, mime_type: Optional[str] = None) -> str:
        """Create data URI from file"""
        if not mime_type:
            # Guess MIME type from extension
            ext = filepath.suffix.lower()
            mime_types = {
                '.png': 'image/png',
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.gif': 'image/gif',
                '.svg': 'image/svg+xml',
                '.pdf': 'application/pdf',
                '.json': 'application/json',
                '.txt': 'text/plain',
                '.html': 'text/html',
                '.css': 'text/css',
                '.js': 'application/javascript'
            }
            mime_type = mime_types.get(ext, 'application/octet-stream')
        
        encoded = self.encode_file(filepath)
        return f"data:{mime_type};base64,{encoded}"
    
    def decode_data_uri(self, data_uri: str) -> tuple[str, str, bytes]:
        """Decode data URI to mime type and data"""
        if not data_uri.startswith('data:'):
            raise ValueError("Invalid data URI")
        
        # Parse data URI
        header, encoded = data_uri[5:].split(',', 1)
        
        # Extract MIME type
        if ';base64' in header:
            mime_type = header.replace(';base64', '')
        else:
            mime_type = header
        
        # Decode data
        decoded = base64.b64decode(encoded)
        
        return mime_type, encoded, decoded


def main():
    parser = argparse.ArgumentParser(description='Base64 Encoder/Decoder')
    parser.add_argument('input', nargs='?', help='Text or file to encode/decode')
    parser.add_argument('-d', '--decode', action='store_true', help='Decode mode')
    parser.add_argument('-f', '--file', action='store_true', help='File mode')
    parser.add_argument('-o', '--output', help='Output file (for decode file mode)')
    parser.add_argument('-u', '--urlsafe', action='store_true', help='Use URL-safe base64')
    parser.add_argument('--url-encode', action='store_true', help='URL encode')
    parser.add_argument('--url-decode', action='store_true', help='URL decode')
    parser.add_argument('--data-uri', action='store_true', help='Create data URI from file')
    parser.add_argument('--mime', help='MIME type for data URI')
    parser.add_argument('-c', '--check', action='store_true', help='Check if input is valid base64')
    parser.add_argument('-w', '--wrap', type=int, help='Wrap output at N characters')
    
    args = parser.parse_args()
    tool = Base64Tool()
    
    # Read input
    if not args.input:
        if args.file:
            print("Error: File path required in file mode")
            sys.exit(1)
        print("Enter text (Ctrl+D when done):")
        text = sys.stdin.read()
        if not args.decode:
            text = text.rstrip('\n')  # Remove trailing newline for encoding
    else:
        if args.file or (Path(args.input).exists() and not args.decode and not args.check):
            filepath = Path(args.input)
            if not filepath.exists():
                print(f"❌ File not found: {filepath}")
                sys.exit(1)
        else:
            text = args.input
    
    try:
        # Check if base64
        if args.check:
            if tool.is_base64(text):
                print("✅ Valid Base64")
                try:
                    decoded = tool.decode_text(text)
                    print(f"Decoded preview: {decoded[:100]}..." if len(decoded) > 100 else f"Decoded: {decoded}")
                except:
                    print("Note: Valid Base64 but cannot decode to UTF-8 text")
            else:
                print("❌ Not valid Base64")
            sys.exit(0)
        
        # URL encoding/decoding
        if args.url_encode:
            result = tool.encode_url(text)
            print(f"🔗 URL Encoded:\n{result}")
            sys.exit(0)
        
        if args.url_decode:
            result = tool.decode_url(text)
            print(f"🔗 URL Decoded:\n{result}")
            sys.exit(0)
        
        # Data URI
        if args.data_uri:
            if not args.file:
                print("Error: --data-uri requires file mode (-f)")
                sys.exit(1)
            result = tool.encode_data_uri(filepath, args.mime)
            print(f"🔗 Data URI:")
            if args.wrap:
                for i in range(0, len(result), args.wrap):
                    print(result[i:i+args.wrap])
            else:
                print(result)
            sys.exit(0)
        
        # Regular encode/decode
        if args.decode:
            # Decode mode
            if args.file and args.output:
                # Decode to file
                with open(args.input, 'r') as f:
                    encoded = f.read()
                tool.decode_file(encoded, Path(args.output), args.urlsafe)
                print(f"✅ Decoded to: {args.output}")
                print(f"Size: {Path(args.output).stat().st_size:,} bytes")
            else:
                # Decode to text
                decoded = tool.decode_text(text, args.urlsafe)
                print(f"🔓 Decoded{'(URL-safe)' if args.urlsafe else ''}:")
                print(decoded)
        else:
            # Encode mode
            if args.file:
                # Encode file
                encoded = tool.encode_file(filepath, args.urlsafe)
                print(f"🔒 Encoded {'(URL-safe) ' if args.urlsafe else ''}file: {filepath}")
                print(f"Original size: {filepath.stat().st_size:,} bytes")
                print(f"Encoded size: {len(encoded):,} characters")
                
                if args.output:
                    with open(args.output, 'w') as f:
                        f.write(encoded)
                    print(f"✅ Saved to: {args.output}")
                else:
                    print("\n📝 Base64:")
                    if args.wrap:
                        for i in range(0, len(encoded), args.wrap):
                            print(encoded[i:i+args.wrap])
                    else:
                        print(encoded)
            else:
                # Encode text
                encoded = tool.encode_text(text, args.urlsafe)
                print(f"🔒 Encoded{'(URL-safe)' if args.urlsafe else ''}:")
                if args.wrap:
                    for i in range(0, len(encoded), args.wrap):
                        print(encoded[i:i+args.wrap])
                else:
                    print(encoded)
                
                if args.output:
                    with open(args.output, 'w') as f:
                        f.write(encoded)
                    print(f"\n✅ Saved to: {args.output}")
    
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()