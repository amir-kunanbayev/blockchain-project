# blockchain-project

A small Bitcoin-style console blockchain written in Python. The SHA-256 hash function is implemented from scratch in its own package and imported by the blockchain modules for the Merkle tree, blocks, Proof of Work mining, and chain verification.

## How to run

Requires Python. No external packages need to be installed. Run all commands from the root project folder (on Windows you can use `py` instead of `python`).

Start a client with a miner name:

```bash
python main.py Miner1
```

By default, the blockchain is saved in `chain.json`. If the file does not exist yet, the program creates it automatically with the genesis block.

To run two clients with the same file, open a second terminal window and start:

```bash
python main.py Miner2
```

Each client reloads the file before every command, so both windows see the latest waiting records and mined blocks.

You can also pass a custom filename as the second argument. Both clients must use the same file:

```bash
python main.py Miner1 my_chain.json
python main.py Miner2 my_chain.json
```

Console menu:

```text
1. Add a record
2. Show waiting records
3. Mine
4. Verify
5. Show blocks and block details
6. Check a record with a Merkle proof
0. Exit
```

Run the unit tests:

```bash
python -m unittest
```

Run the avalanche effect demo (enter two strings that differ by one character):

```bash
python -m mycrypto.avalanche
```

## Hash algorithm

I chose SHA-256 because Bitcoin uses it and its official test vectors are easy to verify. It is implemented from scratch in `mycrypto/sha256.py` without `hashlib` or any other cryptographic libraries. Only the standard constants (`H0` and `K`) are taken from FIPS 180-4. The implementation is tested against the official outputs for `""`, `"abc"`, and the 56-character test string.

## Project structure

The hash function is separated into the `mycrypto` package and imported by `blockchain`.

```text
mycrypto/
  sha256.py       custom SHA-256 implementation
  avalanche.py    counts changed bits between two hashes
blockchain/
  merkle.py       Merkle root, Merkle proof, and proof verification
  block.py        block header, block hash, and genesis block
  storage.py      reads and writes the shared JSON file
  miner.py        Proof of Work mining and miner reward
  validator.py    verifies the entire chain from the genesis block
tests/            unit tests for SHA-256, Merkle tree, mining, and verification
main.py           console client
PROMPTS.md        log of prompts
report/draft.md   draft explanations for the report
```

## How it works

* **Merkle tree (`blockchain/merkle.py`):**  Each record in a block is hashed to form the leaves. Pairs of hashes are joined as lowercase hex strings and hashed again until one Merkle root remains. If a level has an odd number of hashes, the last hash is duplicated.
* **Blocks (`blockchain/block.py`):** a block header contains `number`, `time`, `previous_hash`, `merkle_root`, `miner`, and `nonce`. The block hash is the SHA-256 hash of these header fields joined with `|`.
* **Mining (`blockchain/miner.py`):** puts `reward -> <miner>: 50` first, adds all waiting records, calculates the Merkle root, and increments `nonce` from `0` until the block hash starts with `00`.
* **Verification (`blockchain/validator.py`):** checks block numbers, previous hash links, recalculated Merkle roots, recalculated block hashes, and the `00` prefix (skipped for the genesis block). Prints `Blockchain is valid` or the first error found, for example `Block 2: wrong Merkle root`.

## Known limits

* No real P2P network; clients only share one local JSON file on one computer.
* Concurrent operations are not fully supported. If one client adds a record while another client is mining, the new record may be lost. Clients should perform operations one at a time.
* Proof of Work difficulty is fixed at two leading hex zeros (`00`).
* Block timestamps come from the local system clock and are not validated.
* If someone edits an old record and re-mines that block and every block after it, `Verify` will treat the chain as valid. In real Bitcoin this is prevented by high mining difficulty and distributed network consensus.
* Because SHA-256 is written in pure Python, hashing large inputs is slow.
