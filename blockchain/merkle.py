from mycrypto.sha256 import sha256

def hash_records(records):
    hashes = []
    for record in records:
        hashes.append(sha256(str(record)))
    return hashes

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

def merkle_proof(records, index):
    proof = []
    level = hash_records(records)
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])
        if index % 2 == 0:
            proof.append(["right", level[index + 1]])
        else:
            proof.append(["left", level[index - 1]])
        level = next_level(level)
        index = index // 2
    return proof

def verify_proof(record, proof, root):
    current = sha256(str(record))
    for side, neighbour in proof:
        if side == "right":
            current = sha256(current + neighbour)
        else:
            current = sha256(neighbour + current)
    return current == root