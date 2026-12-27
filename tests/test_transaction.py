import unittest

from account import create_account
from transaction import Transaction


class TestTransaction(unittest.TestCase):

    def setUp(self):
        self.account = create_account("Alice")

    def test_create_transaction(self):
        tx = Transaction(self.account["address"], "Bob", 100, 2)

        self.assertEqual(tx.amount, 100)
        self.assertEqual(tx.fee, 2)

    def test_calculate_hash(self):
        tx = Transaction("Alice", "Bob", 100)
        transaction_id = tx.calculate_hash()

        self.assertEqual(len(transaction_id), 64)

    def test_sign_and_verify(self):
        tx = Transaction(self.account["address"], "Bob", 100)
        tx.sign(self.account["private_key"])

        self.assertTrue(tx.verify(self.account["public_key"]))

    def test_modified_transaction(self):
        tx = Transaction(self.account["address"], "Bob", 100)
        tx.sign(self.account["private_key"])
        tx.amount = 200

        self.assertFalse(tx.verify(self.account["public_key"]))

    def test_invalid_amount(self):
        with self.assertRaises(ValueError):
            Transaction("Alice", "Bob", -10)


if __name__ == "__main__":
    unittest.main()