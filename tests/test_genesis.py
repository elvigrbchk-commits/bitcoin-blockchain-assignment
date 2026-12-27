import os
import tempfile
import unittest

from blockchain import Blockchain


class TestGenesis(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.file_name = os.path.join(
            self.temp_dir.name,
            "genesis_chain.json"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_genesis_block_is_created(self):
        blockchain = Blockchain("TestValidator", self.file_name)

        self.assertEqual(len(blockchain.blocks), 1)
        self.assertEqual(blockchain.blocks[0].index, 0)

    
    def test_genesis_has_initial_validator_stake(self):
        blockchain = Blockchain("TestValidator", self.file_name)

        self.assertEqual(
            blockchain.utxo_set.get_stake("TestValidator"),
            50
        )

        self.assertEqual(
            blockchain.utxo_set.get_balance("TestValidator"),
            0
        )


    def test_genesis_stake_goes_to_wallet_address(self):
        wallet_address = "validator_wallet_address"

        blockchain = Blockchain(
            miner="TestValidator",
            file_name=self.file_name,
            validator_address=wallet_address
        )

        self.assertEqual(
            blockchain.utxo_set.get_stake(wallet_address),
            50
        )

        self.assertEqual(
            blockchain.utxo_set.get_balance(wallet_address),
            0
        )

        self.assertEqual(
            blockchain.utxo_set.get_stake("TestValidator"),
            0
        )


if __name__ == "__main__":
    unittest.main()
