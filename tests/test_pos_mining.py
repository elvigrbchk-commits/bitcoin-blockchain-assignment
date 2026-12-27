
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from account import create_account
from blockchain import Blockchain
from mining import mine_block
from utxo import UTXO
from wallet import save_wallet
import wallet


class TestPOSMining(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

        self.file_name = os.path.join(
            self.temp_dir.name,
            "pos_chain.json"
        )

        self.wallet_dir = os.path.join(
            self.temp_dir.name,
            "wallets"
        )

        self.wallet_patch = patch.object(
            wallet,
            "WALLET_DIR",
            Path(self.wallet_dir)
        )
        self.wallet_patch.start()

        self.validator_a = create_account("Validator A")
        self.validator_b = create_account("Validator B")

        save_wallet(self.validator_a)
        save_wallet(self.validator_b)

        self.blockchain = Blockchain(
            miner="InitialValidator",
            file_name=self.file_name,
            validator_address=self.validator_a["address"]
        )

        # Genesis already gives Validator A 50 locked coins.
        # Add 10 more locked coins to Validator A.
        self.blockchain.utxo_set.add_utxo(
            UTXO(
                "additional_stake_a",
                0,
                self.validator_a["address"],
                10,
                True
            )
        )

        # Give Validator B 40 locked coins.
        self.blockchain.utxo_set.add_utxo(
            UTXO(
                "stake_b",
                0,
                self.validator_b["address"],
                40,
                True
            )
        )

        self.blockchain.save()

    def tearDown(self):
        self.wallet_patch.stop()
        self.temp_dir.cleanup()

    @patch("pos.secrets.randbelow", return_value=0)
    def test_selected_validator_signs_block(self, mock_random):
        initial_balance = self.blockchain.utxo_set.get_balance(
            self.validator_a["address"]
        )

        block = mine_block(self.blockchain)

        self.assertEqual(
            block.miner,
            self.validator_a["address"]
        )

        self.assertTrue(
            block.verify_signature(
                self.validator_a["public_key"]
            )
        )

        self.assertEqual(
            self.blockchain.utxo_set.get_balance(
                self.validator_a["address"]
            ),
            initial_balance + 10
        )

        mock_random.assert_called_once_with(100)

    @patch("pos.secrets.randbelow", return_value=60)
    def test_second_validator_can_mine(self, mock_random):
        block = mine_block(self.blockchain)

        self.assertEqual(
            block.miner,
            self.validator_b["address"]
        )

        self.assertTrue(
            block.verify_signature(
                self.validator_b["public_key"]
            )
        )

        self.assertEqual(
            self.blockchain.utxo_set.get_balance(
                self.validator_b["address"]
            ),
            10
        )

    def test_mining_without_stake_fails(self):
        self.blockchain.utxo_set = type(
            self.blockchain.utxo_set
        )()

        self.blockchain.save()

        with self.assertRaises(ValueError):
            mine_block(self.blockchain)


if __name__ == "__main__":
    unittest.main()
