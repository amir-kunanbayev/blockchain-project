import unittest
from blockchain.block import create_genesis, block_hash
from blockchain.miner import mine_block
from blockchain.validator import verify_chain

class TestVerify(unittest.TestCase):

    def setUp(self):
        self.data = {"blocks": [create_genesis("test")], "waiting": []}
        for i in range(3):
            self.data["waiting"].append("Alice -> Bob: " + str(i))
            mine_block(self.data, "Miner1")
        self.blocks = self.data["blocks"]

    def test_valid(self):
        self.assertEqual(verify_chain(self.blocks), "Blockchain is valid")

    def test_changed_record(self):
        self.blocks[2]["records"][1] = "Alice -> Bob: 1000"
        self.assertEqual(verify_chain(self.blocks), "Block 2: wrong Merkle root")

    def test_changed_previous_hash(self):
        self.blocks[2]["header"]["previous_hash"] = "0" * 64
        self.assertEqual(verify_chain(self.blocks), "Block 2: wrong previous hash")

    def test_changed_number(self):
        self.blocks[1]["header"]["number"] = 5
        self.assertEqual(verify_chain(self.blocks), "Block 1: wrong block number")

    def test_changed_miner(self):
        self.blocks[3]["header"]["miner"] = "Hacker"
        self.assertEqual(verify_chain(self.blocks), "Block 3: wrong block hash")

    def test_no_zeros(self):
        block = self.blocks[3]
        while block["hash"].startswith("00"):
            block["header"]["nonce"] += 1
            block["hash"] = block_hash(block["header"])
        self.assertEqual(verify_chain(self.blocks), "Block 3: hash does not start with 00")

    def test_empty_chain(self):
        self.assertEqual(verify_chain([]), "No genesis block")

    def test_missing_nonce(self):
        del self.blocks[1]["header"]["nonce"]
        self.assertEqual(verify_chain(self.blocks), "Block 1: missing nonce")

if __name__ == "__main__":
    unittest.main()