// hardhat.config.js
require("@nomicfoundation/hardhat-toolbox");
require("dotenv").config();

const { SEPOLIA_RPC_URL, PRIVATE_KEY, ETHERSCAN_API_KEY } = process.env;

/** @type import('hardhat/config').HardhatUserConfig */
const config = {
  solidity: {
    version: "0.8.20",
    settings: {
      optimizer: {
        enabled: true,
        runs: 200, // Optimizes gas costs for frequent interactions
      },
    },
  },
  networks: {
    hardhat: {},
  },
  paths: {
    sources: "./contracts",
    tests: "./test",
    cache: "./cache",
    artifacts: "./artifacts",
  },
};

// Only expose Sepolia when credentials are actually present. A missing key must
// never silently fall back to a zero-valued private key.
if (SEPOLIA_RPC_URL && PRIVATE_KEY) {
  config.networks.sepolia = {
    url: SEPOLIA_RPC_URL,
    accounts: [PRIVATE_KEY],
  };
}

if (ETHERSCAN_API_KEY) {
  config.etherscan = { apiKey: ETHERSCAN_API_KEY };
}

module.exports = config;
