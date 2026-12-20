import sys
from blockchain.storage import load_data, save_data
from blockchain.miner import mine_block
from blockchain.validator import verify_chain
from blockchain.merkle import merkle_proof, verify_proof

AUTHOR = "Amir Kunanbayev"

def show_menu(miner, filename):
    data = load_data(filename)
    print()
    print("=== My Blockchain ===   author: " + AUTHOR + "   interface: handmade")
    print("Miner: " + miner + "   file: " + filename + "   blocks: " + str(len(data["blocks"])))
    print("1. Add a record")
    print("2. Show waiting records")
    print("3. Mine")
    print("4. Verify")
    print("5. Show blocks and block details")
    print("6. Check a record with a Merkle proof")
    print("0. Exit")

def ask_number(text, count):
    answer = input(text)
    if answer.isdecimal() and int(answer) < count:
        return int(answer)
    print("Wrong number")
    return None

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

def mine(filename, miner):
    data = load_data(filename)
    if len(data["blocks"]) == 0:
        print("No genesis block")
        return
    block = mine_block(data, miner)
    save_data(filename, data)
    print("Block number:", block["header"]["number"])
    print("Records:", len(block["records"]))
    print("Merkle root:", block["header"]["merkle_root"])
    print("Found number:", block["header"]["nonce"])
    print("Block hash:", block["hash"])

def verify(filename):
    data = load_data(filename)
    print(verify_chain(data["blocks"]))

def show_blocks(filename):
    blocks = load_data(filename)["blocks"]
    for block in blocks:
        print(block["header"]["number"], block["hash"], "miner:", block["header"]["miner"])
    number = ask_number("Block number for details: ", len(blocks))
    if number is None:
        return
    block = blocks[number]
    for name in block["header"]:
        print(name + ":", block["header"][name])
    print("hash:", block["hash"])
    print("records:")
    for record in block["records"]:
        print("-", record)

def check_record(filename):
    blocks = load_data(filename)["blocks"]
    number = ask_number("Block number: ", len(blocks))
    if number is None:
        return
    block = blocks[number]
    records = block["records"]
    for i in range(len(records)):
        print(i, records[i])
    index = ask_number("Record number: ", len(records))
    if index is None:
        return
    proof = merkle_proof(records, index)
    print("Merkle proof:")
    for side, neighbour in proof:
        print(side, neighbour)
    if verify_proof(records[index], proof, block["header"]["merkle_root"]):
        print("The record is in the block")
    else:
        print("The record is NOT in the block")

def main():
    if len(sys.argv) > 1:
        miner = sys.argv[1]
    else:
        miner = input("Miner name: ")
    while miner.strip() == "":
        miner = input("Miner name cannot be empty: ")
    if len(sys.argv) > 2:
        filename = sys.argv[2]
    else:
        filename = "chain.json"

    while True:
        try:
            show_menu(miner, filename)
            choice = input("Choose: ")
            if choice == "1":
                add_record(filename)
            elif choice == "2":
                show_waiting(filename)
            elif choice == "3":
                mine(filename, miner)
            elif choice == "4":
                verify(filename)
            elif choice == "5":
                show_blocks(filename)
            elif choice == "6":
                check_record(filename)
            elif choice == "0":
                break
            else:
                print("Wrong choice")
        except (ValueError, KeyError, TypeError, IndexError, OSError):
            print("The file is broken, fix it and press Enter")
            input()

if __name__ == "__main__":
    main()