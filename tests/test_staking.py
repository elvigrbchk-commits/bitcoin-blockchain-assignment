import unittest

from account import create_account
from transaction import Transaction
from utxo import UTXO, UTXOSet


class TestStaking(unittest.TestCase):

    def setUp(self):
        self.account = create_account("Validator")
        self.address = self.account["address"]
        self.public_key = self.account["public_key"]
        self.private_key = self.account["private_key"]

        self.utxo_set = UTXOSet()
        self.utxo_set.add_utxo(
            UTXO("genesis_tx", 0, self.address, 50)
        )

    def test_stake_coins(self):
        transaction = Transaction(
            "stake",
            [{"transaction_id": "genesis_tx", "output_number": 0}],
            [{"address": self.address, "amount": 50, "locked": True}],
            note="Stake 50 coins"
        )

        transaction.sign(self.private_key)

        result = self.utxo_set.apply_transaction(
            transaction,
            self.public_key
        )

        self.assertTrue(result)
        self.assertEqual(self.utxo_set.get_balance(self.address), 0)
        self.assertEqual(self.utxo_set.get_stake(self.address), 50)

    def test_unstake_coins(self):
        stake_transaction = Transaction(
            "stake",
            [{"transaction_id": "genesis_tx", "output_number": 0}],
            [{"address": self.address, "amount": 50, "locked": True}]
        )
        stake_transaction.sign(self.private_key)

        self.utxo_set.apply_transaction(
            stake_transaction,
            self.public_key
        )

        stake_id = stake_transaction.calculate_hash()

        unstake_transaction = Transaction(
            "unstake",
            [{"transaction_id": stake_id, "output_number": 0}],
            [{"address": self.address, "amount": 50, "locked": False}]
        )
        unstake_transaction.sign(self.private_key)

        result = self.utxo_set.apply_transaction(
            unstake_transaction,
            self.public_key
        )

        self.assertTrue(result)
        self.assertEqual(self.utxo_set.get_stake(self.address), 0)
        self.assertEqual(self.utxo_set.get_balance(self.address), 50)

    def test_staked_coins_cannot_be_transferred(self):
        stake_transaction = Transaction(
            "stake",
            [{"transaction_id": "genesis_tx", "output_number": 0}],
            [{"address": self.address, "amount": 50, "locked": True}]
        )
        stake_transaction.sign(self.private_key)

        self.utxo_set.apply_transaction(
            stake_transaction,
            self.public_key
        )

        stake_id = stake_transaction.calculate_hash()

        transfer_transaction = Transaction(
            "transfer",
            [{"transaction_id": stake_id, "output_number": 0}],
            [{"address": "recipient", "amount": 50}]
        )
        transfer_transaction.sign(self.private_key)

        with self.assertRaises(ValueError):
            self.utxo_set.apply_transaction(
                transfer_transaction,
                self.public_key
            )


if __name__ == "__main__":
    unittest.main()
