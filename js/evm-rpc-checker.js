#!/usr/bin/env node

/**
 * EVM RPC Checker - JavaScript Version
 * Comprehensive health check tool for any EVM-compatible RPC endpoints
 */

import { ethers } from 'ethers';
import { Command } from 'commander';
import chalk from 'chalk';
import ora from 'ora';
import { table } from 'table';
import fs from 'fs/promises';

// Known chain IDs and names
const CHAIN_NAMES = {
  1: 'Ethereum Mainnet',
  3: 'Ropsten Testnet',
  4: 'Rinkeby Testnet',
  5: 'Goerli Testnet',
  10: 'Optimism',
  56: 'BSC Mainnet',
  97: 'BSC Testnet',
  137: 'Polygon Mainnet',
  250: 'Fantom Opera',
  42161: 'Arbitrum One',
  43114: 'Avalanche C-Chain',
  80001: 'Polygon Mumbai',
  421611: 'Arbitrum Rinkeby',
  11155111: 'Sepolia Testnet',
  8453: 'Base',
  84531: 'Base Goerli',
  324: 'zkSync Era',
  1101: 'Polygon zkEVM',
  59144: 'Linea',
  534352: 'Scroll',
  5000: 'Mantle',
};

// Default RPC endpoints
const DEFAULT_RPCS = {
  ethereum: 'https://eth.llamarpc.com',
  bsc: 'https://bsc-dataseed.binance.org/',
  polygon: 'https://polygon-rpc.com',
  arbitrum: 'https://arb1.arbitrum.io/rpc',
  optimism: 'https://mainnet.optimism.io',
  avalanche: 'https://api.avax.network/ext/bc/C/rpc',
};

class EVMRPCChecker {
  constructor(rpcUrl) {
    this.rpcUrl = rpcUrl;
    this.provider = new ethers.JsonRpcProvider(rpcUrl);
    this.checks = [];
    this.chainId = null;
    this.chainName = null;
  }

  async checkConnection() {
    const spinner = ora('Checking connection...').start();
    const startTime = Date.now();
    
    try {
      const network = await this.provider.getNetwork();
      const elapsed = Date.now() - startTime;
      
      spinner.succeed('Connection check completed');
      
      return {
        test: 'Connection Status',
        success: true,
        connected: true,
        responseTime: `${elapsed}ms`,
        chainId: Number(network.chainId)
      };
    } catch (error) {
      spinner.fail('Connection check failed');
      return {
        test: 'Connection Status',
        success: false,
        error: error.message
      };
    }
  }

  async checkChainId() {
    const spinner = ora('Checking chain ID...').start();
    
    try {
      const network = await this.provider.getNetwork();
      this.chainId = Number(network.chainId);
      this.chainName = CHAIN_NAMES[this.chainId] || `Unknown Chain (ID: ${this.chainId})`;
      
      spinner.succeed('Chain ID check completed');
      
      return {
        test: 'Chain ID',
        success: true,
        chainId: this.chainId,
        chainName: this.chainName,
        hexValue: `0x${this.chainId.toString(16)}`
      };
    } catch (error) {
      spinner.fail('Chain ID check failed');
      return {
        test: 'Chain ID',
        success: false,
        error: error.message
      };
    }
  }

  async checkBlockNumber() {
    const spinner = ora('Checking block number...').start();
    
    try {
      const blockNumber = await this.provider.getBlockNumber();
      
      spinner.succeed('Block number check completed');
      
      return {
        test: 'Block Number',
        success: true,
        blockNumber: blockNumber,
        hexValue: `0x${blockNumber.toString(16)}`
      };
    } catch (error) {
      spinner.fail('Block number check failed');
      return {
        test: 'Block Number',
        success: false,
        error: error.message
      };
    }
  }

  async checkGasPrice() {
    const spinner = ora('Checking gas price...').start();
    
    try {
      const feeData = await this.provider.getFeeData();
      const gasPrice = feeData.gasPrice;
      const maxFeePerGas = feeData.maxFeePerGas;
      const maxPriorityFeePerGas = feeData.maxPriorityFeePerGas;
      
      spinner.succeed('Gas price check completed');
      
      const result = {
        test: 'Gas Price',
        success: true,
        gasPriceWei: gasPrice ? gasPrice.toString() : null,
        gasPriceGwei: gasPrice ? ethers.formatUnits(gasPrice, 'gwei') : null,
        eip1559Supported: !!maxFeePerGas
      };
      
      if (maxFeePerGas) {
        result.maxFeePerGasGwei = ethers.formatUnits(maxFeePerGas, 'gwei');
        result.maxPriorityFeePerGasGwei = maxPriorityFeePerGas ? 
          ethers.formatUnits(maxPriorityFeePerGas, 'gwei') : null;
      }
      
      return result;
    } catch (error) {
      spinner.fail('Gas price check failed');
      return {
        test: 'Gas Price',
        success: false,
        error: error.message
      };
    }
  }

  async checkLatestBlock() {
    const spinner = ora('Checking latest block...').start();
    
    try {
      const block = await this.provider.getBlock('latest');
      const blockTime = new Date(block.timestamp * 1000);
      const age = (Date.now() - blockTime.getTime()) / 1000;
      
      spinner.succeed('Latest block check completed');
      
      return {
        test: 'Latest Block',
        success: true,
        blockNumber: block.number,
        blockHash: block.hash,
        timestamp: blockTime.toISOString(),
        ageSeconds: `${age.toFixed(1)}s`,
        transactions: block.transactions.length,
        gasUsed: block.gasUsed.toString(),
        gasLimit: block.gasLimit.toString(),
        miner: block.miner,
        baseFeePerGas: block.baseFeePerGas ? 
          ethers.formatUnits(block.baseFeePerGas, 'gwei') + ' Gwei' : null
      };
    } catch (error) {
      spinner.fail('Latest block check failed');
      return {
        test: 'Latest Block',
        success: false,
        error: error.message
      };
    }
  }

  async checkBalance(address = '0xde0B295669a9FD93d5F28D9Ec85E40f4cb697BAe') {
    const spinner = ora('Checking balance...').start();
    
    try {
      const balance = await this.provider.getBalance(address);
      const balanceEther = ethers.formatEther(balance);
      
      spinner.succeed('Balance check completed');
      
      return {
        test: 'Balance Check',
        success: true,
        address: address,
        balanceWei: balance.toString(),
        balanceEther: balanceEther,
        formatted: `${parseFloat(balanceEther).toFixed(6)} ETH`
      };
    } catch (error) {
      spinner.fail('Balance check failed');
      return {
        test: 'Balance Check',
        success: false,
        error: error.message
      };
    }
  }

  async checkContractCode() {
    const spinner = ora('Checking contract code access...').start();
    
    // Use USDT contract on Ethereum (works on most chains)
    const contractAddress = '0xdAC17F958D2ee523a2206206994597C13D831ec7';
    
    try {
      const code = await this.provider.getCode(contractAddress);
      const hasCode = code && code !== '0x';
      
      spinner.succeed('Contract code check completed');
      
      return {
        test: 'Contract Code Access',
        success: true,
        canReadContracts: true,
        sampleContract: contractAddress,
        hasCode: hasCode,
        codeSize: code.length
      };
    } catch (error) {
      spinner.fail('Contract code check failed');
      return {
        test: 'Contract Code Access',
        success: false,
        error: error.message
      };
    }
  }

  async checkPerformance() {
    const spinner = ora('Testing performance...').start();
    
    try {
      const startTime = Date.now();
      const promises = [];
      
      // Make 5 concurrent calls
      for (let i = 0; i < 5; i++) {
        promises.push(this.provider.getBlockNumber());
      }
      
      await Promise.all(promises);
      const elapsed = Date.now() - startTime;
      const avgResponse = elapsed / 5;
      
      spinner.succeed('Performance test completed');
      
      return {
        test: 'Performance Test',
        success: true,
        totalTime: `${elapsed}ms`,
        avgResponseTime: `${avgResponse.toFixed(0)}ms`,
        callsMade: 5
      };
    } catch (error) {
      spinner.fail('Performance test failed');
      return {
        test: 'Performance Test',
        success: false,
        error: error.message
      };
    }
  }

  async runAllChecks() {
    console.log(chalk.cyan('\n' + '═'.repeat(60)));
    console.log(chalk.cyan.bold('EVM RPC Health Check'));
    console.log(chalk.gray(`Endpoint: ${this.rpcUrl}`));
    console.log(chalk.gray(`Timestamp: ${new Date().toISOString()}`));
    console.log(chalk.cyan('═'.repeat(60) + '\n'));

    // Run all checks
    const checkMethods = [
      this.checkConnection.bind(this),
      this.checkChainId.bind(this),
      this.checkBlockNumber.bind(this),
      this.checkGasPrice.bind(this),
      this.checkLatestBlock.bind(this),
      this.checkBalance.bind(this),
      this.checkContractCode.bind(this),
      this.checkPerformance.bind(this)
    ];

    for (const checkMethod of checkMethods) {
      const result = await checkMethod();
      this.checks.push(result);
    }

    // Display results
    this.displayResults();
    
    return {
      url: this.rpcUrl,
      timestamp: new Date().toISOString(),
      chainId: this.chainId,
      chainName: this.chainName,
      checks: this.checks,
      summary: this.calculateSummary()
    };
  }

  displayResults() {
    console.log(chalk.yellow('\nResults:\n'));
    
    for (const check of this.checks) {
      const status = check.success ? chalk.green('✅') : chalk.red('❌');
      console.log(`${status} ${chalk.bold(check.test)}`);
      
      for (const [key, value] of Object.entries(check)) {
        if (!['test', 'success', 'error'].includes(key) && value !== null) {
          console.log(chalk.gray(`   ${key}: ${value}`));
        }
      }
      
      if (check.error) {
        console.log(chalk.red(`   ⚠️  Error: ${check.error}`));
      }
      
      console.log();
    }
  }

  calculateSummary() {
    const totalChecks = this.checks.length;
    const passedChecks = this.checks.filter(c => c.success).length;
    const healthScore = (passedChecks / totalChecks) * 100;
    
    let status;
    if (healthScore >= 95) {
      status = '🟢 HEALTHY';
    } else if (healthScore >= 80) {
      status = '🟡 MOSTLY HEALTHY';
    } else if (healthScore >= 60) {
      status = '🟠 DEGRADED';
    } else {
      status = '🔴 UNHEALTHY';
    }
    
    console.log(chalk.cyan('═'.repeat(60)));
    console.log(chalk.bold(`Summary: ${passedChecks}/${totalChecks} checks passed`));
    
    if (this.chainName) {
      console.log(chalk.bold(`Network: ${this.chainName}`));
    }
    
    console.log(chalk.bold(`Health Score: ${healthScore.toFixed(1)}% - ${status}`));
    console.log(chalk.cyan('═'.repeat(60) + '\n'));
    
    return {
      totalChecks,
      passedChecks,
      healthScore,
      status
    };
  }
}

// CLI setup
const program = new Command();

program
  .name('evm-rpc-checker')
  .description('EVM RPC Health Checker - Test any EVM-compatible RPC endpoint')
  .version('1.0.0')
  .argument('[rpc]', 'RPC URL or network name (ethereum, bsc, polygon, arbitrum, optimism, avalanche)')
  .option('-s, --save', 'Save results to JSON file')
  .action(async (rpc, options) => {
    // Default to Ethereum if no argument provided
    if (!rpc) {
      rpc = 'ethereum';
    }
    
    // Check if it's a network name
    if (DEFAULT_RPCS[rpc.toLowerCase()]) {
      const networkName = rpc.toLowerCase();
      rpc = DEFAULT_RPCS[networkName];
      console.log(chalk.blue(`Using ${networkName} RPC: ${rpc}`));
    }
    
    try {
      const checker = new EVMRPCChecker(rpc);
      const results = await checker.runAllChecks();
      
      // Save results if requested
      if (options.save) {
        const filename = `evm_rpc_check_${new Date().toISOString().replace(/[:.]/g, '-')}.json`;
        await fs.writeFile(filename, JSON.stringify(results, null, 2));
        console.log(chalk.green(`\nResults saved to: ${filename}`));
      }
    } catch (error) {
      console.error(chalk.red(`\nError: ${error.message}`));
      process.exit(1);
    }
  });

program.parse();