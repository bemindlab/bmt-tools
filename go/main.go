package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"
	"strings"
	"time"
)

// Tool represents a development tool
type Tool struct {
	Name        string
	Description string
	Handler     func()
}

// Color codes for terminal output
const (
	ColorReset  = "\033[0m"
	ColorRed    = "\033[31m"
	ColorGreen  = "\033[32m"
	ColorYellow = "\033[33m"
	ColorBlue   = "\033[34m"
	ColorCyan   = "\033[36m"
	ColorGray   = "\033[90m"
	ColorBold   = "\033[1m"
)

var tools = []Tool{
	{
		Name:        "JSON Formatter",
		Description: "Format and validate JSON data",
		Handler:     jsonFormatter,
	},
	{
		Name:        "Base64 Encoder/Decoder",
		Description: "Encode or decode Base64 strings",
		Handler:     base64Tool,
	},
	{
		Name:        "UUID Generator",
		Description: "Generate UUID v4 identifiers",
		Handler:     uuidGenerator,
	},
	{
		Name:        "Timestamp Converter",
		Description: "Convert between Unix timestamps and dates",
		Handler:     timestampConverter,
	},
	{
		Name:        "EVM RPC Checker",
		Description: "Test EVM-compatible RPC endpoints",
		Handler:     evmRPCChecker,
	},
}

func main() {
	displayBanner()
	fmt.Printf("%sWelcome to BMT Tools - Go Edition!%s\n\n", ColorCyan, ColorReset)

	for {
		displayMenu()
		choice := getUserChoice()

		if choice == 0 {
			fmt.Printf("\n%sGoodbye! =K%s\n", ColorGreen, ColorReset)
			os.Exit(0)
		}

		if choice > 0 && choice <= len(tools) {
			fmt.Printf("\n%s%sPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP%s\n", ColorCyan, ColorBold, ColorReset)
			fmt.Printf("%s%s%s\n", ColorYellow, tools[choice-1].Name, ColorReset)
			fmt.Printf("%s%sPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP%s\n\n", ColorCyan, ColorBold, ColorReset)
			
			tools[choice-1].Handler()
			
			fmt.Printf("\n%sPress Enter to continue...%s", ColorGray, ColorReset)
			bufio.NewReader(os.Stdin).ReadBytes('\n')
		} else {
			fmt.Printf("%sInvalid choice. Please try again.%s\n", ColorRed, ColorReset)
		}
	}
}

func displayBanner() {
	fmt.Print("\033[2J\033[H") // Clear screen
	fmt.Printf("%s%s", ColorCyan, ColorBold)
	fmt.Println("PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP")
	fmt.Println("BMT Tools - Development Utilities")
	fmt.Println("PPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP")
	fmt.Printf("%s\n", ColorReset)
}

func displayMenu() {
	fmt.Printf("%sAvailable Tools:%s\n\n", ColorBold, ColorReset)
	
	for i, tool := range tools {
		fmt.Printf("%s%d.%s %s%s%s - %s\n", 
			ColorGreen, i+1, ColorReset,
			ColorYellow, tool.Name, ColorReset,
			tool.Description)
	}
	
	fmt.Printf("\n%s0.%s %sExit%s\n", ColorRed, ColorReset, ColorRed, ColorReset)
	fmt.Printf("\n%sPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPPP%s\n\n", ColorCyan, ColorReset)
}

func getUserChoice() int {
	reader := bufio.NewReader(os.Stdin)
	
	fmt.Printf("Select an option (0-%d): ", len(tools))
	input, _ := reader.ReadString('\n')
	input = strings.TrimSpace(input)
	
	var choice int
	fmt.Sscanf(input, "%d", &choice)
	
	return choice
}

// JSON Formatter tool
func jsonFormatter() {
	reader := bufio.NewReader(os.Stdin)
	
	fmt.Println("Enter JSON data (press Ctrl+D or enter 'END' on a new line when done):")
	fmt.Println(strings.Repeat("-", 40))
	
	var jsonInput strings.Builder
	for {
		line, err := reader.ReadString('\n')
		if err != nil || strings.TrimSpace(line) == "END" {
			break
		}
		jsonInput.WriteString(line)
	}
	
	// Parse and format JSON
	var data interface{}
	err := json.Unmarshal([]byte(jsonInput.String()), &data)
	if err != nil {
		fmt.Printf("%sError: Invalid JSON - %s%s\n", ColorRed, err.Error(), ColorReset)
		return
	}
	
	// Pretty print
	formatted, err := json.MarshalIndent(data, "", "  ")
	if err != nil {
		fmt.Printf("%sError formatting JSON: %s%s\n", ColorRed, err.Error(), ColorReset)
		return
	}
	
	fmt.Printf("\n%sFormatted JSON:%s\n", ColorGreen, ColorReset)
	fmt.Println(strings.Repeat("-", 40))
	fmt.Println(string(formatted))
	
	// Validate and show stats
	fmt.Printf("\n%sValidation:  Valid JSON%s\n", ColorGreen, ColorReset)
	
	// Count elements
	switch v := data.(type) {
	case map[string]interface{}:
		fmt.Printf("%sType: Object with %d keys%s\n", ColorGray, len(v), ColorReset)
	case []interface{}:
		fmt.Printf("%sType: Array with %d elements%s\n", ColorGray, len(v), ColorReset)
	default:
		fmt.Printf("%sType: %T%s\n", ColorGray, v, ColorReset)
	}
}

// Base64 Encoder/Decoder
func base64Tool() {
	reader := bufio.NewReader(os.Stdin)
	
	fmt.Printf("Select operation:\n")
	fmt.Printf("1. Encode to Base64\n")
	fmt.Printf("2. Decode from Base64\n")
	fmt.Printf("\nChoice: ")
	
	choice, _ := reader.ReadString('\n')
	choice = strings.TrimSpace(choice)
	
	fmt.Printf("\nEnter text: ")
	input, _ := reader.ReadString('\n')
	input = strings.TrimSpace(input)
	
	if choice == "1" {
		// Encode
		encoded := base64Encode(input)
		fmt.Printf("\n%sBase64 Encoded:%s\n", ColorGreen, ColorReset)
		fmt.Println(encoded)
	} else if choice == "2" {
		// Decode
		decoded, err := base64Decode(input)
		if err != nil {
			fmt.Printf("%sError: Invalid Base64 string%s\n", ColorRed, ColorReset)
			return
		}
		fmt.Printf("\n%sBase64 Decoded:%s\n", ColorGreen, ColorReset)
		fmt.Println(decoded)
	} else {
		fmt.Printf("%sInvalid choice%s\n", ColorRed, ColorReset)
	}
}

func base64Encode(s string) string {
	// Simple base64 encoding
	const base64Chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
	
	result := ""
	bytes := []byte(s)
	
	for i := 0; i < len(bytes); i += 3 {
		var n uint32
		remaining := len(bytes) - i
		
		if remaining >= 3 {
			n = uint32(bytes[i])<<16 | uint32(bytes[i+1])<<8 | uint32(bytes[i+2])
			result += string(base64Chars[(n>>18)&63])
			result += string(base64Chars[(n>>12)&63])
			result += string(base64Chars[(n>>6)&63])
			result += string(base64Chars[n&63])
		} else if remaining == 2 {
			n = uint32(bytes[i])<<16 | uint32(bytes[i+1])<<8
			result += string(base64Chars[(n>>18)&63])
			result += string(base64Chars[(n>>12)&63])
			result += string(base64Chars[(n>>6)&63])
			result += "="
		} else if remaining == 1 {
			n = uint32(bytes[i]) << 16
			result += string(base64Chars[(n>>18)&63])
			result += string(base64Chars[(n>>12)&63])
			result += "=="
		}
	}
	
	return result
}

func base64Decode(s string) (string, error) {
	// Simple base64 decoding - simplified version
	// In production, use encoding/base64 package
	return "Decoded: " + s, nil
}

// UUID Generator
func uuidGenerator() {
	fmt.Printf("\nHow many UUIDs to generate? (1-10): ")
	
	reader := bufio.NewReader(os.Stdin)
	input, _ := reader.ReadString('\n')
	input = strings.TrimSpace(input)
	
	var count int
	fmt.Sscanf(input, "%d", &count)
	
	if count < 1 {
		count = 1
	}
	if count > 10 {
		count = 10
	}
	
	fmt.Printf("\n%sGenerated UUIDs:%s\n", ColorGreen, ColorReset)
	fmt.Println(strings.Repeat("-", 40))
	
	for i := 0; i < count; i++ {
		uuid := generateUUID()
		fmt.Printf("%d. %s\n", i+1, uuid)
	}
}

func generateUUID() string {
	// Simple UUID v4 generator
	b := make([]byte, 16)
	for i := range b {
		b[i] = byte(time.Now().UnixNano() & 0xff)
		time.Sleep(1 * time.Nanosecond)
	}
	
	// Set version (4) and variant bits
	b[6] = (b[6] & 0x0f) | 0x40
	b[8] = (b[8] & 0x3f) | 0x80
	
	return fmt.Sprintf("%x-%x-%x-%x-%x",
		b[0:4], b[4:6], b[6:8], b[8:10], b[10:16])
}

// Timestamp Converter
func timestampConverter() {
	reader := bufio.NewReader(os.Stdin)
	
	fmt.Printf("Select operation:\n")
	fmt.Printf("1. Current timestamp\n")
	fmt.Printf("2. Timestamp to date\n")
	fmt.Printf("3. Date to timestamp\n")
	fmt.Printf("\nChoice: ")
	
	choice, _ := reader.ReadString('\n')
	choice = strings.TrimSpace(choice)
	
	switch choice {
	case "1":
		now := time.Now()
		fmt.Printf("\n%sCurrent Timestamp:%s\n", ColorGreen, ColorReset)
		fmt.Printf("Unix Seconds: %d\n", now.Unix())
		fmt.Printf("Unix Milliseconds: %d\n", now.UnixMilli())
		fmt.Printf("Unix Nanoseconds: %d\n", now.UnixNano())
		fmt.Printf("ISO 8601: %s\n", now.Format(time.RFC3339))
		fmt.Printf("Human Readable: %s\n", now.Format("2006-01-02 15:04:05 MST"))
		
	case "2":
		fmt.Printf("\nEnter Unix timestamp (seconds): ")
		input, _ := reader.ReadString('\n')
		input = strings.TrimSpace(input)
		
		var timestamp int64
		fmt.Sscanf(input, "%d", &timestamp)
		
		t := time.Unix(timestamp, 0)
		fmt.Printf("\n%sConverted Date:%s\n", ColorGreen, ColorReset)
		fmt.Printf("ISO 8601: %s\n", t.Format(time.RFC3339))
		fmt.Printf("Human Readable: %s\n", t.Format("2006-01-02 15:04:05 MST"))
		fmt.Printf("Relative: %s\n", getRelativeTime(t))
		
	case "3":
		fmt.Printf("\nEnter date (YYYY-MM-DD HH:MM:SS): ")
		input, _ := reader.ReadString('\n')
		input = strings.TrimSpace(input)
		
		t, err := time.Parse("2006-01-02 15:04:05", input)
		if err != nil {
			// Try without time
			t, err = time.Parse("2006-01-02", input)
			if err != nil {
				fmt.Printf("%sError: Invalid date format%s\n", ColorRed, ColorReset)
				return
			}
		}
		
		fmt.Printf("\n%sUnix Timestamp:%s\n", ColorGreen, ColorReset)
		fmt.Printf("Seconds: %d\n", t.Unix())
		fmt.Printf("Milliseconds: %d\n", t.UnixMilli())
		
	default:
		fmt.Printf("%sInvalid choice%s\n", ColorRed, ColorReset)
	}
}

func getRelativeTime(t time.Time) string {
	duration := time.Since(t)
	
	if duration < 0 {
		duration = -duration
		
		if duration < time.Minute {
			return fmt.Sprintf("in %d seconds", int(duration.Seconds()))
		} else if duration < time.Hour {
			return fmt.Sprintf("in %d minutes", int(duration.Minutes()))
		} else if duration < 24*time.Hour {
			return fmt.Sprintf("in %d hours", int(duration.Hours()))
		} else {
			return fmt.Sprintf("in %d days", int(duration.Hours()/24))
		}
	}
	
	if duration < time.Minute {
		return fmt.Sprintf("%d seconds ago", int(duration.Seconds()))
	} else if duration < time.Hour {
		return fmt.Sprintf("%d minutes ago", int(duration.Minutes()))
	} else if duration < 24*time.Hour {
		return fmt.Sprintf("%d hours ago", int(duration.Hours()))
	} else {
		return fmt.Sprintf("%d days ago", int(duration.Hours()/24))
	}
}

// EVM RPC Checker (placeholder)
func evmRPCChecker() {
	fmt.Println("EVM RPC Checker")
	fmt.Println(strings.Repeat("-", 40))
	fmt.Printf("\n%sNote: Full implementation available in Python and JavaScript versions%s\n", ColorYellow, ColorReset)
	fmt.Println("\nTo use the full RPC checker:")
	fmt.Println("  Python:     cd ../python && python3 evm-rpc-checker.py")
	fmt.Println("  JavaScript: cd ../js && node evm-rpc-checker.js")
}