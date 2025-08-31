# BMT Tools - JavaScript

JavaScript development and blockchain tools collection.

## Installation

```bash
npm install
```

## Available Tools

### 1. JSON Formatter
Format, validate, and analyze JSON data with advanced features.

```bash
# Interactive mode
node json-formatter.js

# From file
node json-formatter.js -f input.json

# Minify
node json-formatter.js -f input.json -m

# Analyze structure
node json-formatter.js -f input.json -a

# Search for keys
node json-formatter.js -f input.json -s "userId"

# Save to file
node json-formatter.js -f input.json -o output.json
```

**Features:**
- JSON validation with error location
- Pretty formatting with custom indentation
- Minification
- Structure analysis (depth, types, counts)
- Key search functionality
- File I/O support

### 2. EVM RPC Checker
Test any EVM-compatible RPC endpoint (Ethereum, BSC, Polygon, etc.)

```bash
# Test with network name
node evm-rpc-checker.js ethereum
node evm-rpc-checker.js bsc
node evm-rpc-checker.js polygon

# Test custom endpoint
node evm-rpc-checker.js https://your-rpc-url.com

# Save results
node evm-rpc-checker.js ethereum --save
```

**Features:**
- Multi-chain support
- 8 comprehensive health checks
- Performance testing
- JSON export

## Interactive Menu

Run all tools through the interactive menu:

```bash
npm start
# or
node index.js
```

## Requirements

- Node.js 14+
- npm or yarn

## Development

To add new tools:
1. Create a new `.js` file in this directory
2. Add tool configuration to `index.js`
3. Update this README

## License

MIT