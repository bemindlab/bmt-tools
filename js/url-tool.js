#!/usr/bin/env node

/**
 * URL Tool
 * Encode, decode, and parse URLs with various utilities
 */

import { Command } from 'commander';
import chalk from 'chalk';
import { URL } from 'url';
import querystring from 'querystring';

class URLTool {
  encode(text) {
    return encodeURIComponent(text);
  }

  decode(encoded) {
    return decodeURIComponent(encoded);
  }

  encodeBase64URL(text) {
    return Buffer.from(text)
      .toString('base64')
      .replace(/\+/g, '-')
      .replace(/\//g, '_')
      .replace(/=/g, '');
  }

  decodeBase64URL(encoded) {
    // Add padding if needed
    const padding = (4 - (encoded.length % 4)) % 4;
    const padded = encoded + '='.repeat(padding);
    
    // Convert URL-safe to standard base64
    const standard = padded.replace(/-/g, '+').replace(/_/g, '/');
    
    return Buffer.from(standard, 'base64').toString('utf-8');
  }

  parseURL(urlString) {
    try {
      const url = new URL(urlString);
      
      return {
        href: url.href,
        protocol: url.protocol,
        host: url.host,
        hostname: url.hostname,
        port: url.port || (url.protocol === 'https:' ? '443' : '80'),
        pathname: url.pathname,
        search: url.search,
        hash: url.hash,
        origin: url.origin,
        username: url.username,
        password: url.password,
        searchParams: Object.fromEntries(url.searchParams)
      };
    } catch (error) {
      throw new Error(`Invalid URL: ${error.message}`);
    }
  }

  buildURL(components) {
    const url = new URL(components.base || 'https://example.com');
    
    if (components.protocol) url.protocol = components.protocol;
    if (components.hostname) url.hostname = components.hostname;
    if (components.port) url.port = components.port;
    if (components.pathname) url.pathname = components.pathname;
    if (components.hash) url.hash = components.hash;
    
    // Add query parameters
    if (components.params) {
      Object.entries(components.params).forEach(([key, value]) => {
        url.searchParams.append(key, value);
      });
    }
    
    return url.toString();
  }

  parseQueryString(query) {
    // Remove leading ? if present
    if (query.startsWith('?')) {
      query = query.substring(1);
    }
    
    return querystring.parse(query);
  }

  buildQueryString(params) {
    return querystring.stringify(params);
  }

  extractDomain(urlString) {
    try {
      const url = new URL(urlString);
      return url.hostname;
    } catch {
      // Try to extract from partial URL
      const match = urlString.match(/(?:https?:\/\/)?(?:www\.)?([^\/\s]+)/i);
      return match ? match[1] : null;
    }
  }

  isValidURL(urlString) {
    try {
      new URL(urlString);
      return true;
    } catch {
      return false;
    }
  }

  normalizeURL(urlString) {
    try {
      const url = new URL(urlString);
      
      // Remove default ports
      if ((url.protocol === 'http:' && url.port === '80') ||
          (url.protocol === 'https:' && url.port === '443')) {
        url.port = '';
      }
      
      // Remove trailing slash from pathname
      if (url.pathname.endsWith('/') && url.pathname !== '/') {
        url.pathname = url.pathname.slice(0, -1);
      }
      
      // Sort query parameters
      const params = Object.fromEntries(url.searchParams);
      const sortedParams = Object.keys(params)
        .sort()
        .reduce((acc, key) => {
          acc[key] = params[key];
          return acc;
        }, {});
      
      // Clear and rebuild search params
      url.search = '';
      Object.entries(sortedParams).forEach(([key, value]) => {
        url.searchParams.append(key, value);
      });
      
      // Remove empty hash
      if (url.hash === '#') {
        url.hash = '';
      }
      
      return url.toString().toLowerCase();
    } catch (error) {
      throw new Error(`Cannot normalize URL: ${error.message}`);
    }
  }

  shortenURL(urlString, maxLength = 50) {
    if (urlString.length <= maxLength) {
      return urlString;
    }
    
    try {
      const url = new URL(urlString);
      const domain = url.hostname;
      const path = url.pathname + url.search + url.hash;
      
      const availableLength = maxLength - domain.length - 10; // Reserve space for ellipsis
      
      if (availableLength > 0) {
        const shortened = path.substring(0, availableLength / 2) + 
                         '...' + 
                         path.substring(path.length - availableLength / 2);
        return `${url.protocol}//${domain}${shortened}`;
      }
      
      return `${domain.substring(0, maxLength - 3)}...`;
    } catch {
      return urlString.substring(0, maxLength - 3) + '...';
    }
  }
}

// CLI setup
const program = new Command();
const tool = new URLTool();

program
  .name('url-tool')
  .description('URL encoding, decoding, and parsing utilities')
  .version('1.0.0');

program
  .command('encode <text>')
  .description('URL encode text')
  .option('-b, --base64', 'Use base64 URL encoding')
  .action((text, options) => {
    try {
      const encoded = options.base64 
        ? tool.encodeBase64URL(text)
        : tool.encode(text);
      
      console.log(chalk.green('✅ Encoded:'));
      console.log(encoded);
      
      // Show comparison
      if (!options.base64) {
        const ratio = ((encoded.length / text.length) * 100).toFixed(1);
        console.log(chalk.gray(`\nOriginal: ${text.length} chars`));
        console.log(chalk.gray(`Encoded: ${encoded.length} chars (${ratio}%)`));
      }
    } catch (error) {
      console.error(chalk.red(`❌ Error: ${error.message}`));
      process.exit(1);
    }
  });

program
  .command('decode <encoded>')
  .description('URL decode text')
  .option('-b, --base64', 'Use base64 URL decoding')
  .action((encoded, options) => {
    try {
      const decoded = options.base64
        ? tool.decodeBase64URL(encoded)
        : tool.decode(encoded);
      
      console.log(chalk.green('✅ Decoded:'));
      console.log(decoded);
    } catch (error) {
      console.error(chalk.red(`❌ Error: ${error.message}`));
      process.exit(1);
    }
  });

program
  .command('parse <url>')
  .description('Parse URL components')
  .action((url) => {
    try {
      const parsed = tool.parseURL(url);
      
      console.log(chalk.green('✅ URL Components:'));
      console.log(chalk.gray('─'.repeat(40)));
      
      Object.entries(parsed).forEach(([key, value]) => {
        if (key === 'searchParams' && Object.keys(value).length > 0) {
          console.log(chalk.cyan(`${key}:`));
          Object.entries(value).forEach(([param, val]) => {
            console.log(`  ${param}: ${val}`);
          });
        } else if (value && (typeof value !== 'object' || Object.keys(value).length > 0)) {
          console.log(`${chalk.cyan(key)}: ${value}`);
        }
      });
    } catch (error) {
      console.error(chalk.red(`❌ Error: ${error.message}`));
      process.exit(1);
    }
  });

program
  .command('build')
  .description('Build URL from components')
  .option('-b, --base <url>', 'Base URL', 'https://example.com')
  .option('-h, --hostname <host>', 'Hostname')
  .option('-p, --port <port>', 'Port number')
  .option('-P, --pathname <path>', 'Path')
  .option('-q, --query <params>', 'Query parameters (key=value,key2=value2)')
  .option('-H, --hash <hash>', 'Hash/fragment')
  .action((options) => {
    try {
      const components = {
        base: options.base,
        hostname: options.hostname,
        port: options.port,
        pathname: options.pathname,
        hash: options.hash,
        params: {}
      };
      
      // Parse query parameters
      if (options.query) {
        options.query.split(',').forEach(pair => {
          const [key, value] = pair.split('=');
          if (key && value) {
            components.params[key] = value;
          }
        });
      }
      
      const url = tool.buildURL(components);
      
      console.log(chalk.green('✅ Built URL:'));
      console.log(url);
    } catch (error) {
      console.error(chalk.red(`❌ Error: ${error.message}`));
      process.exit(1);
    }
  });

program
  .command('validate <url>')
  .description('Validate URL format')
  .action((url) => {
    const isValid = tool.isValidURL(url);
    
    if (isValid) {
      console.log(chalk.green('✅ Valid URL'));
      
      // Show normalized version
      try {
        const normalized = tool.normalizeURL(url);
        if (normalized !== url) {
          console.log(chalk.yellow('\n📝 Normalized version:'));
          console.log(normalized);
        }
      } catch {}
    } else {
      console.log(chalk.red('❌ Invalid URL'));
      
      // Try to identify the issue
      if (!url.includes('://')) {
        console.log(chalk.yellow('Hint: Missing protocol (http:// or https://)'));
      }
    }
  });

program
  .command('normalize <url>')
  .description('Normalize URL format')
  .action((url) => {
    try {
      const normalized = tool.normalizeURL(url);
      
      console.log(chalk.green('✅ Normalized URL:'));
      console.log(normalized);
      
      if (normalized !== url) {
        console.log(chalk.gray('\nChanges made:'));
        if (url.toLowerCase() !== url) {
          console.log(chalk.gray('- Converted to lowercase'));
        }
        if (url.includes(':80') || url.includes(':443')) {
          console.log(chalk.gray('- Removed default port'));
        }
        if (url.endsWith('/') && !normalized.endsWith('/')) {
          console.log(chalk.gray('- Removed trailing slash'));
        }
      }
    } catch (error) {
      console.error(chalk.red(`❌ Error: ${error.message}`));
      process.exit(1);
    }
  });

program
  .command('extract <url>')
  .description('Extract domain from URL')
  .action((url) => {
    const domain = tool.extractDomain(url);
    
    if (domain) {
      console.log(chalk.green('✅ Domain:'));
      console.log(domain);
    } else {
      console.log(chalk.red('❌ Could not extract domain'));
    }
  });

program.parse();