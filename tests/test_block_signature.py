import unittest

from block import Block
from rsa import generate_keys

from account import generate_address
from verification import verify_block
from merkle_tree import build_merkle_tree

class TestBlockSignature(unittest.TestCase):

    def setUp(self):
        self.public_key, self.private_key = generate_keys(512)

        self.block = Block(
            index=1,
            timestamp=1234567890,
            previous_hash="a" * 64,
            merkle_root="b" * 64,
            miner="validator_A",
            nonce=0,
            records=["Transaction 1"]
        )

    def test_sign_block(self):
        signature = self.block.sign_block(self.private_key)

        self.assertIsNotNone(signature)
        self.assertIsInstance(signature, int)

    def test_verify_valid_signature(self):
        self.block.sign_block(self.private_key)

        self.assertTrue(
            self.block.verify_signature(self.public_key)
        )

    def test_verify_without_signature(self):
        self.assertFalse(
            self.block.verify_signature(self.public_key)
        )

    def test_verify_with_wrong_key(self):
        self.block.sign_block(self.private_key)

        wrong_public_key, _ = generate_keys(512)

        self.assertFalse(
            self.block.verify_signature(wrong_public_key)
        )

    def test_modified_block(self):
        self.block.sign_block(self.private_key)

        self.block.miner = "validator_B"

        self.assertFalse(
            self.block.verify_signature(self.public_key)
        )
    def test_verify_block_with_wrong_public_key(self):
        wrong_public_key, _ = generate_keys(512)

        merkle_root = build_merkle_tree(["Transaction 1"])[-1][0]

        block = Block(
            index=1,
            timestamp=1234567890,
            previous_hash="a" * 64,
            merkle_root=merkle_root,
            miner=generate_address(self.public_key),
            nonce=0,
            records=["Transaction 1"]
        )

        block.sign_block(self.private_key, wrong_public_key)

        self.assertFalse(verify_block(block))

if __name__ == "__main__":
    unittest.main()
