import os
import tempfile
import unittest

from blockchain import Blockchain
from mining import mine_block
from verification import verify_blockchain

class TestBlockchain(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.file_name = os.path.join(
            self.temp_dir.name, "test_chain.json"
        )
        self.blockchain = Blockchain("TestMiner", self.file_name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_genesis_block(self):
        self.assertEqual(len(self.blockchain.blocks), 1)
        self.assertEqual(self.blockchain.blocks[0].index, 0)

    def test_add_record(self):
        self.blockchain.add_record("Alice -> Bob: 10")
        self.assertEqual(len(self.blockchain.pending_records), 1)

    def test_mining(self):
        self.blockchain.add_record("Alice -> Bob: 10")
        block = mine_block(self.blockchain)

        self.assertEqual(block.index, 1)
        self.assertTrue(block.calculate_hash().startswith("00"))

    def test_pending_records_cleared(self):
        self.blockchain.add_record("Alice -> Bob: 10")
        mine_block(self.blockchain)

        self.assertEqual(len(self.blockchain.pending_records), 0)

    def test_valid_blockchain(self):
        self.blockchain.add_record("Alice -> Bob: 10")
        mine_block(self.blockchain)

        self.assertTrue(verify_blockchain(self.blockchain))

    
    def test_tampered_blockchain(self):
        self.blockchain.add_record("Alice -> Bob: 10")
        mine_block(self.blockchain)

        self.blockchain.blocks[1].records.append("Tampered record")
        self.blockchain.save()

        self.assertFalse(verify_blockchain(self.blockchain))


if __name__ == "__main__":
    unittest.main()
