import unittest
from blockchain.block import create_genesis, block_hash
from blockchain.miner import mine_block

class TestMining(unittest.TestCase):

    def setUp(self):
        self.data = {"blocks": [create_genesis("test")], "waiting": ["Alice -> Bob: 30"]}

    def test_hash_starts_with_zeros(self):
        block = mine_block(self.data, "Miner1")
        self.assertTrue(block["hash"].startswith("00"))
        self.assertEqual(block["hash"], block_hash(block["header"]))

    def test_records(self):
        block = mine_block(self.data, "Miner1")
        self.assertEqual(block["records"], ["reward -> Miner1: 50", "Alice -> Bob: 30"])
        self.assertEqual(self.data["waiting"], [])

    def test_only_reward(self):
        self.data["waiting"] = []
        block = mine_block(self.data, "Miner1")
        self.assertEqual(block["records"], ["reward -> Miner1: 50"])

    def test_previous_hash(self):
        block = mine_block(self.data, "Miner1")
        self.assertEqual(block["header"]["previous_hash"], self.data["blocks"][0]["hash"])

if __name__ == "__main__":
    unittest.main()