import unittest

from utxo import UTXO, UTXOSet
from transaction import Transaction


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
        self.utxo_set = UTXOSet()
        self.utxo_set.add_utxo(UTXO("abc123", 0, "Alice", 100))
        self.utxo_set.add_utxo(UTXO("def456", 0, "Alice", 50, True))
        self.utxo_set.add_utxo(UTXO("ghi789", 0, "Bob", 30))

    def test_add_utxo(self):
        self.assertEqual(len(self.utxo_set.utxos), 3)

    def test_get_utxo(self):
        utxo = self.utxo_set.get_utxo("abc123", 0)
        self.assertEqual(utxo.amount, 100)

    def test_get_balance(self):
        self.assertEqual(self.utxo_set.get_balance("Alice"), 100)
        self.assertEqual(self.utxo_set.get_balance("Bob"), 30)

    def test_remove_utxo(self):
        self.utxo_set.remove_utxo("abc123", 0)
        self.assertEqual(self.utxo_set.get_balance("Alice"), 0)

    def test_get_spendable_utxos(self):
        available = self.utxo_set.get_spendable_utxos("Alice")
        self.assertEqual(len(available), 1)
        self.assertEqual(available[0].amount, 100)
    def test_apply_transaction(self):
        wallet = UTXOSet()
        wallet.add_utxo(UTXO("abc123", 0, "Alice", 100))

        transaction = Transaction(
            "transfer",
            [
                {
                    "transaction_id": "abc123",
                    "output_number": 0
                }
            ],
            [
                {"address": "Bob", "amount": 70},
                {"address": "Alice", "amount": 30}
            ]
        )

        self.assertTrue(wallet.apply_transaction(transaction))
        self.assertEqual(wallet.get_balance("Alice"), 30)
        self.assertEqual(wallet.get_balance("Bob"), 70)

    def test_double_spending_prevention(self):
        wallet = UTXOSet()
        wallet.add_utxo(UTXO("abc123", 0, "Alice", 100))

        transaction = Transaction(
            "transfer",
            [
                {
                    "transaction_id": "abc123",
                    "output_number": 0
                }
            ],
            [{"address": "Bob", "amount": 100}]
        )

        wallet.apply_transaction(transaction)

        with self.assertRaises(ValueError):
            wallet.apply_transaction(transaction)
    def test_insufficient_input_amount(self):
        wallet = UTXOSet()
        wallet.add_utxo(UTXO("abc123", 0, "Alice", 100))

        transaction = Transaction(
            "transfer",
            [{"transaction_id": "abc123", "output_number": 0}],
            [{"address": "Bob", "amount": 150}]
        )

        with self.assertRaises(ValueError):
            wallet.apply_transaction(transaction)

        self.assertEqual(wallet.get_balance("Alice"), 100)

    def test_locked_utxo_cannot_be_spent(self):
        wallet = UTXOSet()
        wallet.add_utxo(UTXO("abc123", 0, "Alice", 100, True))

        transaction = Transaction(
            "transfer",
            [{"transaction_id": "abc123", "output_number": 0}],
            [{"address": "Bob", "amount": 100}]
        )

        with self.assertRaises(ValueError):
            wallet.apply_transaction(transaction)

        self.assertEqual(len(wallet.utxos), 1)
    def test_duplicate_inputs(self):
        wallet = UTXOSet()
        wallet.add_utxo(UTXO("abc123", 0, "Alice", 100))

        transaction = Transaction(
            "transfer",
            [
                {"transaction_id": "abc123", "output_number": 0},
                {"transaction_id": "abc123", "output_number": 0}
            ],
            [{"address": "Bob", "amount": 100}]
        )

        with self.assertRaises(ValueError):
            wallet.apply_transaction(transaction)

        self.assertEqual(wallet.get_balance("Alice"), 100)

    def test_missing_input_utxo(self):
        wallet = UTXOSet()

        transaction = Transaction(
            "transfer",
            [{"transaction_id": "unknown", "output_number": 0}],
            [{"address": "Bob", "amount": 100}]
        )

        with self.assertRaises(ValueError):
            wallet.apply_transaction(transaction)


if __name__ == "__main__":
    unittest.main()
