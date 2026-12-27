import os
import tempfile
import unittest

from account import create_account
from blockchain import Blockchain
from mining import mine_block
from wallet import save_wallet


class TestFaucet(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.file_name = os.path.join(
            self.temp_dir.name,
            "test_chain.json"
        )

        self.account = create_account("TestValidator")
        save_wallet(self.account)

        self.address = self.account["address"]

        self.blockchain = Blockchain(
            miner="TestValidator",
            file_name=self.file_name,
            validator_address=self.address
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_faucet_gives_100_coins_after_mining(self):
        self.blockchain.request_faucet(self.address)

        self.assertEqual(
            self.blockchain.utxo_set.get_balance(self.address),
            0
        )

        mine_block(self.blockchain)

        self.assertEqual(
            self.blockchain.utxo_set.get_balance(self.address),
            110
        )

    def test_faucet_cannot_be_requested_twice(self):
        self.blockchain.request_faucet(self.address)

        with self.assertRaises(ValueError):
            self.blockchain.request_faucet(self.address)

    def test_faucet_addresses_are_saved(self):
        self.blockchain.request_faucet(self.address)

        loaded_blockchain = Blockchain(
            "TestValidator",
            self.file_name,
            validator_address=self.address
        )

        self.assertIn(
            self.address,
            loaded_blockchain.faucet_addresses
        )

        self.assertEqual(
            loaded_blockchain.utxo_set.get_balance(self.address),
            0
        )

        mine_block(loaded_blockchain)

        reloaded_blockchain = Blockchain(
            "TestValidator",
            self.file_name,
            validator_address=self.address
        )

        self.assertEqual(
            reloaded_blockchain.utxo_set.get_balance(self.address),
            110
        )


if __name__ == "__main__":
    unittest.main()
