import os
import tempfile
import unittest

from blockchain import Blockchain
from utxo import UTXO


class TestUTXOPersistence(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.file_name = os.path.join(
            self.temp_dir.name,
            "test_chain.json"
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_save_and_load_utxo(self):
        blockchain = Blockchain("TestMiner", self.file_name)

        utxo = UTXO(
            transaction_id="transaction_1",
            output_number=0,
            address="validator_A",
            amount=50,
            locked=True
        )

        blockchain.utxo_set.add_utxo(utxo)
        blockchain.save()

        loaded_blockchain = Blockchain(
            "TestMiner",
            self.file_name
        )

        loaded_utxo = loaded_blockchain.utxo_set.get_utxo(
            "transaction_1",
            0
        )

        self.assertIsNotNone(loaded_utxo)
        self.assertEqual(loaded_utxo.address, "validator_A")
        self.assertEqual(loaded_utxo.amount, 50)
        self.assertTrue(loaded_utxo.locked)

    def test_save_and_load_multiple_utxos(self):
        blockchain = Blockchain("TestMiner", self.file_name)

        blockchain.utxo_set.add_utxo(
            UTXO("transaction_1", 0, "Alice", 100)
        )

        blockchain.utxo_set.add_utxo(
            UTXO("transaction_2", 0, "Bob", 50, True)
        )

        blockchain.save()

        loaded_blockchain = Blockchain(
            "TestMiner",
            self.file_name
        )

        self.assertEqual(
            len(loaded_blockchain.utxo_set.utxos),
            3
        )

        self.assertEqual(
            loaded_blockchain.utxo_set.get_balance("Alice"),
            100
        )

        self.assertEqual(
            loaded_blockchain.utxo_set.get_stake("Bob"),
            50
        )

        self.assertEqual(
            loaded_blockchain.utxo_set.get_stake("TestMiner"),
            50
        )

        self.assertEqual(
            loaded_blockchain.utxo_set.get_balance("TestMiner"),
            0
        )


if __name__ == "__main__":
    unittest.main()
