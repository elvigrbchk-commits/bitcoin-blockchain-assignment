import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from wallet import save_wallet, load_wallet


class TestWallet(unittest.TestCase):

    def setUp(self):
        self.account = {
            "name": "Alice",
            "address": "test_address",
            "public_key": (17, 3233),
            "private_key": (2753, 3233)
        }

        self.temp_dir = tempfile.TemporaryDirectory()
        self.wallet_dir = Path(self.temp_dir.name)

        self.patcher = patch("wallet.WALLET_DIR", self.wallet_dir)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.temp_dir.cleanup()

    def test_save_wallet(self):
        wallet_path = save_wallet(self.account)

        self.assertTrue(wallet_path.exists())

    def test_load_wallet(self):
        save_wallet(self.account)
        loaded = load_wallet(self.account["address"])

        self.assertEqual(loaded["name"], "Alice")
        self.assertEqual(loaded["address"], "test_address")
        self.assertEqual(loaded["public_key"], (17, 3233))
        self.assertEqual(loaded["private_key"], (2753, 3233))

    def test_load_missing_wallet(self):
        with self.assertRaises(FileNotFoundError):
            load_wallet("unknown_address")


if __name__ == "__main__":
    unittest.main()