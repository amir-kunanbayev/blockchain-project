from blockchain.merkle import merkle_root
from blockchain.block import block_hash

def verify_chain(blocks):
    if len(blocks) == 0:
        return "No genesis block"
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