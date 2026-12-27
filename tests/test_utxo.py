import unittest

from account import create_account
from transaction import Transaction
from utxo import UTXO, UTXOSet


class TestUTXO(unittest.TestCase):

    def setUp(self):
        self.utxo = UTXO("abc123", 0, "Alice", 100)

    def test_create_utxo(self):
        self.assertEqual(self.utxo.amount, 100)
        self.assertEqual(self.utxo.address, "Alice")
        self.assertFalse(self.utxo.locked)

    def test_get_id(self):
        self.assertEqual(self.utxo.get_id(), "abc123:0")

    def test_is_spendable(self):
        self.assertTrue(self.utxo.is_spendable("Alice"))
        self.assertFalse(self.utxo.is_spendable("Bob"))

    def test_locked_utxo(self):
        locked = UTXO("def456", 0, "Alice", 50, True)
        self.assertFalse(locked.is_spendable("Alice"))

    def test_invalid_amount(self):
        with self.assertRaises(ValueError):
            UTXO("abc123", 0, "Alice", -10)


class TestUTXOSet(unittest.TestCase):

    def setUp(self):
        self.account = create_account("Alice")
        self.address = self.account["address"]
        self.public_key = self.account["public_key"]
        self.private_key = self.account["private_key"]

        self.utxo_set = UTXOSet()
        self.utxo_set.add_utxo(
            UTXO("abc123", 0, self.address, 100)
        )
        self.utxo_set.add_utxo(
            UTXO("def456", 0, self.address, 50, True)
        )
        self.utxo_set.add_utxo(
            UTXO("ghi789", 0, "Bob", 30)
        )

    def create_transaction(self, inputs, outputs, fee=0):
        transaction = Transaction(
            "transfer",
            inputs,
            outputs,
            fee=fee
        )
        transaction.sign(self.private_key)
        return transaction

    def test_add_utxo(self):
        self.assertEqual(len(self.utxo_set.utxos), 3)

    def test_get_utxo(self):
        utxo = self.utxo_set.get_utxo("abc123", 0)
        self.assertEqual(utxo.amount, 100)

    def test_get_balance(self):
        self.assertEqual(self.utxo_set.get_balance(self.address), 100)
        self.assertEqual(self.utxo_set.get_balance("Bob"), 30)

    def test_remove_utxo(self):
        self.utxo_set.remove_utxo("abc123", 0)
        self.assertEqual(self.utxo_set.get_balance(self.address), 0)

    def test_get_spendable_utxos(self):
        available = self.utxo_set.get_spendable_utxos(self.address)
        self.assertEqual(len(available), 1)
        self.assertEqual(available[0].amount, 100)

    def test_apply_transaction(self):
        transaction = self.create_transaction(
            [{"transaction_id": "abc123", "output_number": 0}],
            [
                {"address": "Bob", "amount": 70},
                {"address": self.address, "amount": 30}
            ]
        )

        self.assertTrue(
            self.utxo_set.apply_transaction(
                transaction,
                self.public_key
            )
        )

        self.assertEqual(self.utxo_set.get_balance(self.address), 30)
        self.assertEqual(self.utxo_set.get_balance("Bob"), 100)

    def test_double_spending_prevention(self):
        transaction = self.create_transaction(
            [{"transaction_id": "abc123", "output_number": 0}],
            [{"address": "Bob", "amount": 100}]
        )

        self.utxo_set.apply_transaction(transaction, self.public_key)

        with self.assertRaises(ValueError):
            self.utxo_set.apply_transaction(
                transaction,
                self.public_key
            )

    def test_insufficient_input_amount(self):
        transaction = self.create_transaction(
            [{"transaction_id": "abc123", "output_number": 0}],
            [{"address": "Bob", "amount": 150}]
        )

        with self.assertRaises(ValueError):
            self.utxo_set.apply_transaction(
                transaction,
                self.public_key
            )

        self.assertEqual(self.utxo_set.get_balance(self.address), 100)

    def test_locked_utxo_cannot_be_spent(self):
        transaction = self.create_transaction(
            [{"transaction_id": "def456", "output_number": 0}],
            [{"address": "Bob", "amount": 50}]
        )

        with self.assertRaises(ValueError):
            self.utxo_set.apply_transaction(
                transaction,
                self.public_key
            )

    def test_duplicate_inputs(self):
        transaction = self.create_transaction(
            [
                {"transaction_id": "abc123", "output_number": 0},
                {"transaction_id": "abc123", "output_number": 0}
            ],
            [{"address": "Bob", "amount": 100}]
        )

        with self.assertRaises(ValueError):
            self.utxo_set.apply_transaction(
                transaction,
                self.public_key
            )

    def test_missing_input_utxo(self):
        transaction = self.create_transaction(
            [{"transaction_id": "unknown", "output_number": 0}],
            [{"address": "Bob", "amount": 100}]
        )

        with self.assertRaises(ValueError):
            self.utxo_set.apply_transaction(
                transaction,
                self.public_key
            )

    def test_invalid_signature(self):
        transaction = self.create_transaction(
            [{"transaction_id": "abc123", "output_number": 0}],
            [{"address": "Bob", "amount": 100}]
        )

        transaction.signature += 1

        with self.assertRaises(ValueError):
            self.utxo_set.apply_transaction(
                transaction,
                self.public_key
            )

    def test_transaction_fee(self):
        transaction = self.create_transaction(
            [{"transaction_id": "abc123", "output_number": 0}],
            [
                {"address": "Bob", "amount": 70},
                {"address": self.address, "amount": 20}
            ],
            fee=10
        )

        self.assertTrue(
            self.utxo_set.apply_transaction(
                transaction,
                self.public_key
            )
        )

        self.assertEqual(self.utxo_set.get_balance("Bob"), 100)
        self.assertEqual(self.utxo_set.get_balance(self.address), 20)

    def test_insufficient_amount_with_fee(self):
        transaction = self.create_transaction(
            [{"transaction_id": "abc123", "output_number": 0}],
            [{"address": "Bob", "amount": 95}],
            fee=10
        )

        with self.assertRaises(ValueError):
            self.utxo_set.apply_transaction(
                transaction,
                self.public_key
            )

        self.assertEqual(self.utxo_set.get_balance(self.address), 100)

    def test_create_change_output(self):
        change = self.utxo_set.create_change_output(
            self.address, 100, 70, 10
        )

        self.assertEqual(
            change,
            {"address": self.address, "amount": 20}
        )

    def test_no_change_output(self):
        change = self.utxo_set.create_change_output(
            self.address, 100, 90, 10
        )

        self.assertIsNone(change)

    def test_create_transaction_outputs(self):
        inputs, outputs = self.utxo_set.create_transaction_outputs(
            self.address, "Bob", 70, 10
        )

        self.assertEqual(len(inputs), 1)
        self.assertEqual(outputs[0]["address"], "Bob")
        self.assertEqual(outputs[0]["amount"], 70)
        self.assertEqual(outputs[1]["address"], self.address)
        self.assertEqual(outputs[1]["amount"], 20)


if __name__ == "__main__":
    unittest.main()
