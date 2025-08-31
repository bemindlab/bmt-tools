#!/usr/bin/env node

/**
 * JSON Formatter & Validator
 * Format, validate, and analyze JSON data
 */

import { Command } from 'commander';
import chalk from 'chalk';
import fs from 'fs/promises';
import { stdin as input, stdout as output } from 'process';
import readline from 'readline';

class JSONFormatter {
  constructor() {
    this.stats = {};
  }

  async readInput() {
    console.log(chalk.cyan('Enter JSON data (Ctrl+D when done):'));
    console.log(chalk.gray('─'.repeat(40)));
    
    const rl = readline.createInterface({ input, output });
    let jsonInput = '';
    
    return new Promise((resolve) => {
      rl.on('line', (line) => {
        jsonInput += line + '\n';
      });
      
      rl.on('close', () => {
        resolve(jsonInput);
      });
    });
  }

  validate(jsonString) {
    try {
      const parsed = JSON.parse(jsonString);
      return { valid: true, data: parsed, error: null };
    } catch (error) {
      return { valid: false, data: null, error: error.message };
    }
  }

  format(data, indent = 2) {
    return JSON.stringify(data, null, indent);
  }

  minify(data) {
    return JSON.stringify(data);
  }

  analyze(data) {
    const stats = {
      type: Array.isArray(data) ? 'array' : typeof data,
      size: JSON.stringify(data).length,
      depth: this.getDepth(data),
      keyCount: 0,
      arrayItems: 0,
      nullValues: 0,
      stringValues: 0,
      numberValues: 0,
      booleanValues: 0
    };

    if (Array.isArray(data)) {
      stats.arrayItems = data.length;
      data.forEach(item => this.countTypes(item, stats));
    } else if (typeof data === 'object' && data !== null) {
      stats.keyCount = Object.keys(data).length;
      this.countTypes(data, stats);
    }

    return stats;
  }

  getDepth(obj, currentDepth = 0) {
    if (typeof obj !== 'object' || obj === null) {
      return currentDepth;
    }

    let maxDepth = currentDepth;
    const values = Array.isArray(obj) ? obj : Object.values(obj);
    
    for (const value of values) {
      const depth = this.getDepth(value, currentDepth + 1);
      maxDepth = Math.max(maxDepth, depth);
    }

    return maxDepth;
  }

  countTypes(obj, stats) {
    if (obj === null) {
      stats.nullValues++;
      return;
    }

    if (Array.isArray(obj)) {
      obj.forEach(item => this.countTypes(item, stats));
      return;
    }

    if (typeof obj === 'object') {
      Object.values(obj).forEach(value => this.countTypes(value, stats));
      return;
    }

    switch (typeof obj) {
      case 'string':
        stats.stringValues++;
        break;
      case 'number':
        stats.numberValues++;
        break;
      case 'boolean':
        stats.booleanValues++;
        break;
    }
  }

  displayStats(stats) {
    console.log(chalk.yellow('\n📊 JSON Analysis:'));
    console.log(chalk.gray('─'.repeat(40)));
    
    const items = [
      ['Type', stats.type],
      ['Size', `${stats.size} bytes`],
      ['Depth', stats.depth],
    ];

    if (stats.type === 'object') {
      items.push(['Keys', stats.keyCount]);
    } else if (stats.type === 'array') {
      items.push(['Items', stats.arrayItems]);
    }

    if (stats.stringValues > 0) items.push(['Strings', stats.stringValues]);
    if (stats.numberValues > 0) items.push(['Numbers', stats.numberValues]);
    if (stats.booleanValues > 0) items.push(['Booleans', stats.booleanValues]);
    if (stats.nullValues > 0) items.push(['Nulls', stats.nullValues]);

    items.forEach(([label, value]) => {
      console.log(`${chalk.cyan(label.padEnd(10))}: ${value}`);
    });
  }

  findKeys(data, searchKey) {
    const results = [];
    
    const search = (obj, path = '') => {
      if (typeof obj !== 'object' || obj === null) return;
      
      if (Array.isArray(obj)) {
        obj.forEach((item, index) => {
          search(item, `${path}[${index}]`);
        });
      } else {
        Object.entries(obj).forEach(([key, value]) => {
          const currentPath = path ? `${path}.${key}` : key;
          
          if (key.toLowerCase().includes(searchKey.toLowerCase())) {
            results.push({ path: currentPath, value });
          }
          
          search(value, currentPath);
        });
      }
    };
    
    search(data);
    return results;
  }
}

// CLI setup
const program = new Command();

program
  .name('json-formatter')
  .description('JSON Formatter, Validator & Analyzer')
  .version('1.0.0')
  .option('-f, --file <path>', 'Read JSON from file')
  .option('-o, --output <path>', 'Write formatted JSON to file')
  .option('-m, --minify', 'Minify JSON output')
  .option('-i, --indent <spaces>', 'Indentation spaces (default: 2)', '2')
  .option('-a, --analyze', 'Show JSON analysis')
  .option('-s, --search <key>', 'Search for keys in JSON')
  .option('-v, --validate-only', 'Only validate, don\'t format')
  .action(async (options) => {
    const formatter = new JSONFormatter();
    let jsonString;

    try {
      // Read input
      if (options.file) {
        jsonString = await fs.readFile(options.file, 'utf-8');
        console.log(chalk.blue(`Reading from: ${options.file}`));
      } else {
        jsonString = await formatter.readInput();
      }

      // Validate
      const { valid, data, error } = formatter.validate(jsonString);
      
      if (!valid) {
        console.log(chalk.red('\n❌ Invalid JSON'));
        console.log(chalk.red(`Error: ${error}`));
        
        // Try to show where the error might be
        const match = error.match(/position (\d+)/);
        if (match) {
          const position = parseInt(match[1]);
          const lines = jsonString.split('\n');
          let currentPos = 0;
          
          for (let i = 0; i < lines.length; i++) {
            if (currentPos + lines[i].length >= position) {
              console.log(chalk.red(`\nError near line ${i + 1}:`));
              console.log(chalk.gray(lines[Math.max(0, i - 1)]));
              console.log(chalk.yellow(lines[i]));
              console.log(chalk.gray(lines[Math.min(lines.length - 1, i + 1)]));
              break;
            }
            currentPos += lines[i].length + 1;
          }
        }
        
        process.exit(1);
      }

      console.log(chalk.green('\n✅ Valid JSON'));

      if (options.validateOnly) {
        process.exit(0);
      }

      // Search for keys
      if (options.search) {
        const results = formatter.findKeys(data, options.search);
        
        if (results.length > 0) {
          console.log(chalk.yellow(`\n🔍 Found ${results.length} matches for "${options.search}":`));
          console.log(chalk.gray('─'.repeat(40)));
          
          results.forEach(({ path, value }) => {
            const valueStr = typeof value === 'object' 
              ? JSON.stringify(value, null, 2).split('\n')[0] + '...'
              : JSON.stringify(value);
            console.log(`${chalk.cyan(path)}: ${valueStr}`);
          });
        } else {
          console.log(chalk.yellow(`\nNo keys found matching "${options.search}"`));
        }
      }

      // Format
      const formatted = options.minify 
        ? formatter.minify(data)
        : formatter.format(data, parseInt(options.indent));

      // Output
      if (options.output) {
        await fs.writeFile(options.output, formatted);
        console.log(chalk.green(`\n✅ Written to: ${options.output}`));
      } else if (!options.analyze && !options.search) {
        console.log(chalk.yellow('\n📝 Formatted JSON:'));
        console.log(chalk.gray('─'.repeat(40)));
        console.log(formatted);
      }

      // Analyze
      if (options.analyze) {
        const stats = formatter.analyze(data);
        formatter.displayStats(stats);
      }

    } catch (error) {
      console.error(chalk.red(`\nError: ${error.message}`));
      process.exit(1);
    }
  });

program.parse();