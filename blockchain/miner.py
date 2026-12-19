from blockchain.block import create_block, block_hash

REWARD = 50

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