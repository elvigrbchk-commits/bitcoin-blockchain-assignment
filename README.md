# bitcoin-blockchain-assignment
# Bitcoin Blockchain Simulation

## Project Overview

This project is a simplified Bitcoin blockchain simulation implemented in Python. It demonstrates the basic principles of blockchain technology, cryptographic hashing, Merkle Trees, Proof of Work mining, and blockchain verification.

The application runs through a command-line interface and stores blockchain data in a JSON file.

## Features

- SHA-256 hashing implemented in Python.
- Merkle Tree construction.
- Merkle Proof generation and verification.
- Block creation and hash calculation.
- Blockchain storage using JSON.
- Genesis Block creation.
- Proof of Work mining.
- Mining reward of 50 units.
- Blockchain integrity verification.
- Detection of modified records.
- Command-line interface.

## Project Structure

```text
bitcoin-blockchain-assignment/
│
├── tests/
│   ├── test_hash.py
│   ├── test_merkle.py
│   └── test_blockchain.py
│
├── block.py
├── blockchain.py
├── hash_function.py
├── main.py
├── merkle_tree.py
├── mining.py
├── verification.py
├── chain.json
├── PROMPTS.md
└── README.md
```

## Requirements

- Python 3.10 or newer
- No external cryptographic libraries are required.

## Installation

Clone the repository:

```bash
git clone https://github.com/elvigrbchk-commits/bitcoin-blockchain-assignment.git
```

Navigate to the project directory:

```bash
cd bitcoin-blockchain-assignment
```

## Running the Application

Start the command-line application:

```bash
python3 main.py
```

Enter a miner name and select an operation from the menu.

### Available Operations

1. Add transaction
2. Mine block
3. Display blockchain
4. Verify blockchain
5. Exit

## Main Components

### 1. SHA-256 Hash Function

The `hash_function.py` module implements the SHA-256 hashing algorithm. It accepts strings and bytes and returns a 256-bit hash represented as a hexadecimal string.

### 2. Merkle Tree

The `merkle_tree.py` module builds a Merkle Tree from transaction records. It calculates the Merkle Root and supports Merkle Proof generation and verification.

### 3. Block

The `block.py` module defines the Block class. Each block contains an index, timestamp, previous block hash, Merkle Root, miner name, nonce, and transaction records.

### 4. Blockchain

The `blockchain.py` module manages the blockchain, creates the Genesis Block, stores pending transactions, and saves and loads data from a JSON file.

### 5. Mining

The `mining.py` module implements a simple Proof of Work mechanism. It searches for a nonce that produces a block hash beginning with `00`.

The miner receives a reward of 50 units.

### 6. Verification

The `verification.py` module checks block hashes, Merkle Roots, previous block references, block indexes, and Proof of Work conditions.

## Running Tests

Run all unit tests:

```bash
python3 -m unittest discover -s tests -v
```

Run individual test modules:

```bash
python3 -m unittest tests/test_hash.py -v
python3 -m unittest tests/test_merkle.py -v
python3 -m unittest tests/test_blockchain.py -v
```

## Data Storage

Blockchain data is stored in `chain.json`.

The file contains:
- Block information
- Transaction records
- Pending transactions

The JSON file is used as a shared storage mechanism for the application.

## Known Limitations

- This is an educational blockchain simulation, not a production cryptocurrency.
- The Proof of Work difficulty is intentionally low.
- The application does not implement real peer-to-peer networking.
- JSON file storage does not provide database-level transaction safety or concurrent-write protection.
- Mining rewards are simulated and have no monetary value.
- The implementation does not include digital signatures or wallet management.

## Repository

GitHub: https://github.com/elvigrbchk-commits/bitcoin-blockchain-assignment

Branch: `assignment-1`

## Academic Use

This project was developed as part of a blockchain technology assignment. Contributions from external tools are documented in `PROMPTS.md` and in the project report.