# BMT Tools

🛠️ **A comprehensive collection of development utilities for everyday programming tasks**

This toolkit provides essential tools that developers need daily - from JSON formatting and hash generation to URL encoding and blockchain RPC testing. Available in Python, JavaScript, and Go for maximum flexibility.

## 🎯 Purpose

BMT Tools is designed to be your local Swiss Army knife for development, eliminating the need to:
- Search for online tools for simple tasks
- Install separate utilities for each function
- Remember complex command-line syntax
- Switch between different tools and websites

## 📁 Project Structure

```
bmt-tools/
├── python/                 # Python implementations
│   ├── main.py            # Interactive menu
│   ├── json_formatter.py  # JSON tools
│   ├── hash_generator.py  # Hash generation
│   ├── base64_tool.py     # Base64 encoding
│   └── evm-rpc-checker.py # Blockchain RPC testing
├── js/                    # JavaScript implementations
│   ├── index.js           # Interactive menu
│   ├── json-formatter.js  # JSON tools
│   ├── url-tool.js        # URL utilities
│   └── evm-rpc-checker.js # Blockchain RPC testing
└── go/                    # Go implementations
    └── main.go            # All tools with menu
```

## 🚀 Quick Start

### Python
```bash
cd python/
pip install web3  # Only for blockchain tools
python3 main.py   # Interactive menu
```

### JavaScript
```bash
cd js/
npm install
npm start  # Interactive menu
```

### Go
```bash
cd go/
go run main.go  # Interactive menu
```

## 🔧 Available Tools

### 📝 Data Processing Tools

#### JSON Formatter
- **Features**: Format, validate, minify, analyze structure, compare files
- **Languages**: Python, JavaScript, Go
- **Use cases**: API debugging, config validation, data analysis

#### Base64 Encoder/Decoder
- **Features**: Encode/decode text and files, URL-safe mode, data URIs
- **Languages**: Python, Go
- **Use cases**: JWT tokens, data encoding, email attachments

#### URL Tool
- **Features**: Encode/decode, parse components, build URLs, validate
- **Languages**: JavaScript
- **Use cases**: API development, web scraping, URL manipulation

### 🔐 Security & Cryptography

#### Hash Generator
- **Features**: MD5, SHA family, BLAKE2, HMAC, file hashing
- **Languages**: Python
- **Use cases**: Password hashing, file verification, checksums

#### UUID Generator
- **Features**: Generate UUID v4 identifiers
- **Languages**: Go
- **Use cases**: Database IDs, unique identifiers

### ⏰ Time & Date Tools

#### Timestamp Converter
- **Features**: Unix timestamp conversion, relative time, multiple formats
- **Languages**: Go
- **Use cases**: Log analysis, date calculations

### ⛓️ Blockchain Tools

#### EVM RPC Checker
- **Features**: Test any EVM-compatible blockchain RPC endpoint
- **Languages**: Python (web3.py), JavaScript (ethers.js)
- **Networks**: Ethereum, BSC, Polygon, Arbitrum, Optimism, Avalanche
- **Use cases**: Node monitoring, endpoint validation

## 💡 Example Usage

### Python Examples
```bash
# Format and analyze JSON
python3 json_formatter.py data.json -a

# Generate SHA256 hash
python3 hash_generator.py "Hello World" -a sha256

# Encode file to Base64
python3 base64_tool.py -f image.png

# Test Ethereum RPC
python3 evm-rpc-checker.py ethereum
```

### JavaScript Examples
```bash
# Format JSON with analysis
node json-formatter.js -f data.json -a

# Parse URL components
node url-tool.js parse "https://api.example.com/v1/users?page=1"

# Encode URL
node url-tool.js encode "hello world & special chars"

# Test blockchain RPC
node evm-rpc-checker.js polygon
```

### Go Examples
```bash
# Run interactive menu
go run main.go

# Build and run
go build -o bmt-tools
./bmt-tools
```

## 🎨 Features

- **🖥️ Interactive Menus**: User-friendly interfaces in all languages
- **⚡ CLI Support**: Direct command-line usage for automation
- **🎨 Colored Output**: Clear, readable terminal output
- **📊 Detailed Analysis**: Comprehensive information for each tool
- **🔄 Cross-Platform**: Works on Windows, macOS, and Linux
- **🚫 No External Services**: Everything runs locally

## 🔜 Planned Tools

### Development
- [ ] JWT Decoder/Validator
- [ ] Regex Tester
- [ ] SQL Formatter
- [ ] Diff Tool
- [ ] Color Converter

### DevOps
- [ ] Log Analyzer
- [ ] Environment Variable Manager
- [ ] Docker Inspector
- [ ] Port Scanner

### API Testing
- [ ] HTTP Client
- [ ] WebSocket Tester
- [ ] GraphQL Explorer
- [ ] gRPC Client

## 🤝 Contributing

We welcome contributions! To add a new tool:

1. **Choose a language** - Pick Python, JavaScript, or Go
2. **Create the tool** - Follow existing patterns
3. **Update the menu** - Add to the interactive menu
4. **Document it** - Update README files
5. **Submit PR** - Create a pull request

### Guidelines
- Tools should solve real developer problems
- Include both interactive and CLI modes
- Add comprehensive help text
- Follow language conventions
- Write clear documentation

## 📋 Requirements

- **Python**: 3.6+ (web3 for blockchain tools)
- **Node.js**: 14+ with npm
- **Go**: 1.19+

## 📄 License

MIT License - Free for personal and commercial use

---

**BMT Tools** - Making development tasks simple, fast, and local. No more hunting for online tools or remembering complex commands!