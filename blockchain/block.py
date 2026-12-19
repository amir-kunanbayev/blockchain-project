from datetime import datetime
from mycrypto.sha256 import sha256
from blockchain.merkle import merkle_root

def get_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def block_hash(header):
    text = str(header["number"]) + "|"
    text += header["time"] + "|"
    text += header["previous_hash"] + "|"
    text += header["merkle_root"] + "|"
    text += header["miner"] + "|"
    text += str(header["nonce"])
    return sha256(text)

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