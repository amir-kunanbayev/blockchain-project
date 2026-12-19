import unittest
from mycrypto.sha256 import sha256
from blockchain.merkle import merkle_root, merkle_proof, verify_proof

class TestMerkle(unittest.TestCase):

    def test_one_record(self):
        self.assertEqual(merkle_root(["a"]), sha256("a"))

    def test_two_records(self):
        self.assertEqual(merkle_root(["a", "b"]), "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da")

    def test_three_records(self):
        self.assertEqual(merkle_root(["a", "b", "c"]), "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38")

    def test_proof(self):
        for count in range(1, 10):
            records = []
            for i in range(count):
                records.append("record " + str(i))
            root = merkle_root(records)
            for i in range(count):
                proof = merkle_proof(records, i)
                self.assertTrue(verify_proof(records[i], proof, root))
                self.assertFalse(verify_proof("fake", proof, root))

if __name__ == "__main__":
    unittest.main()