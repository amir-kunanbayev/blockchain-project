# Assignment 1

This is a small blockchain in Python. I can open two terminals and run `python main.py Miner1` in one and `python main.py Miner2` in the other. Both use the same `chain.json` file, so Miner2 can check a block that Miner1 just mined.

## Task 1. SHA-256

The same SHA-256 function hashes both records and block headers. It converts text to bytes and adds padding so the input fits into 64-byte chunks. Each chunk goes through 64 rounds, and the next chunk starts with the result of the previous one. The final hash has 64 hex digits.

The avalanche demo shows how much one letter can change the result. For `hello` and `hellp`, 131 of the 256 bits were different.

[`mycrypto/sha256.py`, lines 90-103](https://github.com/amir-kunanbayev/blockchain-project/blob/00c6b7bbb6869a1a1c14136be83c2b53d51a7de6/mycrypto/sha256.py#L90-L103)

```python
def sha256(data):
    if isinstance(data, str):
        data = data.encode("utf-8")
    message = pad_message(data)
    state = H0
    for start in range(0, len(message), 64):
        block = message[start:start + 64]
        words = block_to_words(block)
        w = expand_words(words)
        state = compress_block(state, w)
    result = ""
    for number in state:
        result += format(number, "08x")
    return result
```

## Task 2. Merkle tree

Each record has its own hash. The program joins pairs of hashes as text, left first, and hashes each pair. With three hashes, the first two form a pair and the third is paired with a copy of itself. The program repeats this until one hash is left, the Merkle root.

With just one record, the loop never runs. Its hash is already the root.

[`blockchain/merkle.py`, lines 9-23](https://github.com/amir-kunanbayev/blockchain-project/blob/00c6b7bbb6869a1a1c14136be83c2b53d51a7de6/blockchain/merkle.py#L9-L23)

```python
def next_level(level):
    result = []
    for i in range(0, len(level), 2):
        result.append(sha256(level[i] + level[i + 1]))
    return result

def merkle_root(records):
    if len(records) == 0:
        return sha256("")
    level = hash_records(records)
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])
        level = next_level(level)
    return level[0]
```

## Task 3. Blocks and the shared file

When the program creates `chain.json`, it also creates block 0. This is the genesis block, so its previous hash is 64 zeros. The next block stores the hash of block 0 in `previous_hash`.

The records stay in the body of the block. The header contains their Merkle root, so the miner can change the nonce and hash just the header on each try. The file also keeps a separate list called `waiting` for records that have not been mined yet.

[`blockchain/block.py`, lines 17-29](https://github.com/amir-kunanbayev/blockchain-project/blob/00c6b7bbb6869a1a1c14136be83c2b53d51a7de6/blockchain/block.py#L17-L29)

```python
def create_block(number, previous_hash, miner, records):
    header = {
        "number": number,
        "time": get_time(),
        "previous_hash": previous_hash,
        "merkle_root": merkle_root(records),
        "miner": miner,
        "nonce": 0
    }
    return {"header": header, "hash": block_hash(header), "records": records}

def create_genesis(message):
    return create_block(0, "0" * 64, "genesis", [message])
```

## Task 4. Mining

Miner1 added three records, but the program showed `Records: 4`. The extra record was `reward -> Miner1: 50`, which goes first and counts towards the Merkle root.

The nonce starts at 0. If the hash does not start with `00`, the miner adds 1 to the nonce and tries again. In this run, the first block took 18 tries because the working nonce was 17. Once the block is added, the waiting list is empty.

[`blockchain/miner.py`, lines 5-20](https://github.com/amir-kunanbayev/blockchain-project/blob/00c6b7bbb6869a1a1c14136be83c2b53d51a7de6/blockchain/miner.py#L5-L20)

```python
def mine_block(data, miner):
    records = ["reward -> " + miner + ": " + str(REWARD)]
    for record in data["waiting"]:
        records.append(record)

    last_block = data["blocks"][-1]
    number = last_block["header"]["number"] + 1
    block = create_block(number, last_block["hash"], miner, records)

    while not block["hash"].startswith("00"):
        block["header"]["nonce"] += 1
        block["hash"] = block_hash(block["header"])

    data["blocks"].append(block)
    data["waiting"] = []
    return block
```

## Task 5. Checking the chain

Verify starts at block 0 and stops at the first error. It checks the block number and the link to the previous block, then calculates the Merkle root and the block hash again. Every block except block 0 also needs a hash starting with `00`.

Changing `Alice -> Bob: 30` to `Alice -> Bob: 31` in the file gave `Block 1: wrong Merkle root`. The amount changed in the record, but the header still had the root for the old amount.

[`blockchain/validator.py`, lines 7-25](https://github.com/amir-kunanbayev/blockchain-project/blob/00c6b7bbb6869a1a1c14136be83c2b53d51a7de6/blockchain/validator.py#L7-L25)

```python
    previous_hash = "0" * 64
    for i in range(len(blocks)):
        block = blocks[i]
        header = block["header"]
        for name in ["number", "time", "previous_hash", "merkle_root", "miner", "nonce"]:
            if name not in header:
                return "Block " + str(i) + ": missing " + name
        if header["number"] != i:
            return "Block " + str(i) + ": wrong block number"
        if header["previous_hash"] != previous_hash:
            return "Block " + str(i) + ": wrong previous hash"
        if header["merkle_root"] != merkle_root(block["records"]):
            return "Block " + str(i) + ": wrong Merkle root"
        if block["hash"] != block_hash(header):
            return "Block " + str(i) + ": wrong block hash"
        if i > 0 and not block["hash"].startswith("00"):
            return "Block " + str(i) + ": hash does not start with 00"
        previous_hash = block["hash"]
    return "Blockchain is valid"
```

## Task 6. Console client

When I choose option 1, the client removes extra spaces at the start and end of the record. It skips empty input and saves any other line in `waiting`. Miner2 can see it with option 2 because the client reads the file again.

The two windows work best when they take turns. If Miner2 adds a record while Miner1 is still mining, Miner1 can overwrite it when saving the block.

[`main.py`, lines 29-44](https://github.com/amir-kunanbayev/blockchain-project/blob/00c6b7bbb6869a1a1c14136be83c2b53d51a7de6/main.py#L29-L44)

```python
def add_record(filename):
    record = input("Record (example: Alice -> Bob: 30): ").strip()
    if record == "":
        print("Empty record")
        return
    data = load_data(filename)
    data["waiting"].append(record)
    save_data(filename, data)
    print("Record added")

def show_waiting(filename):
    data = load_data(filename)
    if len(data["waiting"]) == 0:
        print("No waiting records")
    for record in data["waiting"]:
        print("-", record)
```

## Test run

All 22 tests passed with `python -m unittest`. The two clients took turns mining three blocks in a fresh file. These nonce values are from one run. The time in the header changes between runs, so the results can be different.

| Block | Miner | Records including the reward | Nonce |
| --- | --- | ---: | ---: |
| 1 | Miner1 | 4 | 17 |
| 2 | Miner2 | 2 | 517 |
| 3 | Miner1 | 1 | 131 |

Option 6 checked `Bob -> Carol: 15` in block 1. It was record 2 because the reward was record 0 and `Alice -> Bob: 30` was record 1. The proof had two neighbouring hashes, one on the right and one on the left. With just the record and these two hashes, the verifier got the same root as the one in the header.

Block 3 had only the reward. Its Merkle root was the hash of that one record. Before the edit described in Task 5, Verify printed `Blockchain is valid`.

## My contribution

I worked on the blockchain project, updated the code, and prepared the README. I used ChatGPT for code review, testing, and feedback on possible improvements. All 22 unit tests passed, and the program was tested with two clients using the same blockchain file.
