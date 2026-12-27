import json
import os
import tempfile
import unittest

from blockchain import Blockchain
from block import Block
from rsa import generate_keys


class TestBlockchainSignature(unittest.TestCase):

    def test_save_and_load_block_signature(self):
        public_key, private_key = generate_keys(512)

        with tempfile.TemporaryDirectory() as temp_dir:
            file_name = os.path.join(temp_dir, "chain.json")

            blockchain = Blockchain(
                miner="validator_A",
                file_name=file_name
            )

            block = Block(
                index=1,
                timestamp=1234567890,
                previous_hash="a" * 64,
                merkle_root="b" * 64,
                miner="validator_A",
                nonce=0,
                records=["Transaction 1"]
            )

            block.sign_block(private_key, public_key)

            blockchain.blocks.append(block)
            blockchain.save()

            with open(file_name, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.assertEqual(
                data["blocks"][1]["signature"],
                block.signature
            )
            self.assertEqual(
                data["blocks"][1]["validator_public_key"],
                list(public_key)
            )

            loaded_blockchain = Blockchain(
                miner="validator_A",
                file_name=file_name
            )

            loaded_block = loaded_blockchain.blocks[1]

            self.assertEqual(
                loaded_block.signature,
                block.signature
            )
            self.assertEqual(
                loaded_block.validator_public_key,
                public_key
            )
            self.assertTrue(loaded_block.verify_signature())


if __name__ == "__main__":
    unittest.main()
