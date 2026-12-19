import unittest
from mycrypto.sha256 import sha256, pad_message
from mycrypto.avalanche import count_different_bits

class TestSha256(unittest.TestCase):

    def test_empty(self):
        self.assertEqual(sha256(""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855")

    def test_abc(self):
        self.assertEqual(sha256("abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")

    def test_56_characters(self):
        text = "abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"
        self.assertEqual(sha256(text), "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1")

    def test_text_and_bytes(self):
        self.assertEqual(sha256("abc"), sha256(b"abc"))

    def test_padding(self):
        self.assertEqual(len(pad_message(b"a" * 55)), 64)
        self.assertEqual(len(pad_message(b"a" * 56)), 128)

    def test_avalanche(self):
        changed = count_different_bits(sha256("hello"), sha256("hellp"))
        self.assertEqual(changed, 131)

if __name__ == "__main__":
    unittest.main()