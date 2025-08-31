# BMT Tools - Go

Go development and blockchain tools collection.

## Installation

```bash
go mod download
```

## Building

```bash
go build -o bmt-tools
```

## Available Tools

### 1. JSON Formatter
Format and validate JSON data.

**Features:**
- JSON validation
- Pretty printing with indentation
- Structure analysis
- Interactive input

### 2. Base64 Encoder/Decoder
Encode and decode Base64 strings.

**Features:**
- Text to Base64 encoding
- Base64 to text decoding
- Interactive mode

### 3. UUID Generator
Generate UUID v4 identifiers.

**Features:**
- Generate 1-10 UUIDs at once
- Standard UUID v4 format

### 4. Timestamp Converter
Convert between Unix timestamps and human-readable dates.

**Features:**
- Current timestamp display
- Unix timestamp to date conversion
- Date to Unix timestamp conversion
- Relative time display
- Multiple format support

### 5. EVM RPC Checker
Placeholder for EVM RPC checking (full implementation in Python/JS).

## Running

### Interactive Menu
```bash
go run main.go
# or after building
./bmt-tools
```

The interactive menu allows you to:
- Select tools from a numbered list
- Run tools with guided input
- Return to menu after each operation

## Development

To add new tools:
1. Add a new handler function in `main.go`
2. Register it in the `tools` slice
3. Update this README

## Color Output

The Go version includes colored terminal output for better readability:
- =â Green: Success messages
- =4 Red: Error messages
- =á Yellow: Tool names and highlights
- =5 Cyan: Headers and borders
- « Gray: Subtle information

## Requirements

- Go 1.19+

## License

MIT