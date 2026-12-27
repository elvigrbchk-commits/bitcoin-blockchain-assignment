
import os
import tempfile
import unittest

from account import create_account
from blockchain import Blockchain
from mining import mine_block
from transaction import Transaction
from verification import verify_blockchain
from wallet import save_wallet


class TestBlockchain(unittest.TestCase):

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

        # Lock the initial Genesis reward as stake.
        genesis_id = self.blockchain.blocks[0].calculate_hash()

        stake_transaction = Transaction(
            "stake",
            [
                {
                    "transaction_id": genesis_id,
                    "output_number": 0
                }
            ],
            [
                {
                    "address": self.address,
                    "amount": 50,
                    "locked": True
                }
            ],
            note="Initial validator stake"
        )

        stake_transaction.sign(self.account["private_key"])

        self.blockchain.utxo_set.apply_transaction(
            stake_transaction,
            self.account["public_key"]
        )

        self.blockchain.save()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_genesis_block(self):
        self.assertEqual(len(self.blockchain.blocks), 1)
        self.assertEqual(self.blockchain.blocks[0].index, 0)

    def test_add_record(self):
        self.blockchain.add_record("Alice -> Bob: 10")

        self.assertEqual(
            len(self.blockchain.pending_records),
            1
        )

    def test_mining(self):
        self.blockchain.add_record("Alice -> Bob: 10")

        block = mine_block(self.blockchain)

        self.assertEqual(block.index, 1)
        self.assertEqual(block.miner, self.address)
        self.assertIsNotNone(block.signature)
        self.assertTrue(block.verify_signature())

    def test_block_reward(self):
        initial_balance = self.blockchain.utxo_set.get_balance(
            self.address
        )

        mine_block(self.blockchain)

        self.assertEqual(
            self.blockchain.utxo_set.get_balance(self.address),
            initial_balance + 10
        )

    def test_pending_records_cleared(self):
        self.blockchain.add_record("Alice -> Bob: 10")

        mine_block(self.blockchain)

        self.assertEqual(
            len(self.blockchain.pending_records),
            0
        )

    def test_valid_blockchain(self):
        self.blockchain.add_record("Alice -> Bob: 10")

        mine_block(self.blockchain)

        self.assertTrue(
            verify_blockchain(self.blockchain)
        )

    def test_tampered_blockchain(self):
        self.blockchain.add_record("Alice -> Bob: 10")

        mine_block(self.blockchain)

        self.blockchain.blocks[1].records.append(
            "Tampered record"
        )

        self.blockchain.save()

        self.assertFalse(
            verify_blockchain(self.blockchain)
        )


if __name__ == "__main__":
    unittest.main()
