import unittest

from rsa import generate_keys
from account import generate_address
from transaction import Transaction
from utxo import UTXO, UTXOSet


class TestStaking(unittest.TestCase):

    def setUp(self):
        self.public_key, self.private_key = generate_keys(512)
        self.address = generate_address(self.public_key)

        self.utxo_set = UTXOSet()
        self.utxo_set.add_utxo(
            UTXO("initial_transaction", 0, self.address, 100)
        )

    def create_signed_transaction(self, transaction_type, inputs, outputs):
        transaction = Transaction(
            transaction_type,
            inputs,
            outputs
        )
        transaction.sign(self.private_key)
        return transaction

    def test_stake_locks_coins(self):
        transaction = self.create_signed_transaction(
            "stake",
            [{"transaction_id": "initial_transaction", "output_number": 0}],
            [
                {
                    "address": self.address,
                    "amount": 60,
                    "locked": True
                },
                {
                    "address": self.address,
                    "amount": 40
                }
            ]
        )

        self.assertTrue(
            self.utxo_set.apply_transaction(transaction, self.public_key)
        )
        self.assertEqual(self.utxo_set.get_balance(self.address), 40)
        self.assertEqual(self.utxo_set.get_stake(self.address), 60)

    def test_unstake_returns_coins(self):
        self.test_stake_locks_coins()

        stake_utxo = next(
            utxo
            for utxo in self.utxo_set.utxos.values()
            if utxo.locked
        )

        transaction = self.create_signed_transaction(
            "unstake",
            [{
                "transaction_id": stake_utxo.transaction_id,
                "output_number": stake_utxo.output_number
            }],
            [{
                "address": self.address,
                "amount": 60
            }]
        )

        self.assertTrue(
            self.utxo_set.apply_transaction(transaction, self.public_key)
        )
        self.assertEqual(self.utxo_set.get_stake(self.address), 0)
        self.assertEqual(self.utxo_set.get_balance(self.address), 100)

    def test_stake_is_not_spendable(self):
        self.test_stake_locks_coins()

        with self.assertRaises(ValueError):
            self.utxo_set.select_utxos(self.address, 101)

    def test_unstake_cannot_use_unlocked_utxo(self):
        transaction = self.create_signed_transaction(
            "unstake",
            [{"transaction_id": "initial_transaction", "output_number": 0}],
            [{"address": self.address, "amount": 100}]
        )

        with self.assertRaises(ValueError):
            self.utxo_set.apply_transaction(transaction, self.public_key)

    def test_stake_requires_locked_output(self):
        transaction = self.create_signed_transaction(
            "stake",
            [{"transaction_id": "initial_transaction", "output_number": 0}],
            [{"address": self.address, "amount": 100}]
        )

        with self.assertRaises(ValueError):
            self.utxo_set.apply_transaction(transaction, self.public_key)

    def test_get_validators(self):
        self.test_stake_locks_coins()

        validators = self.utxo_set.get_validators()

        self.assertEqual(validators[self.address], 60)


if __name__ == "__main__":
    unittest.main()
