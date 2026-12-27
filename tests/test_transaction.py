import unittest

from account import create_account
from transaction import Transaction


class TestTransaction(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.account = create_account("Alice")

    def create_transaction(self):
        return Transaction(
            "transfer",
            [
                {
                    "transaction_id": "abc123",
                    "output_number": 0
                }
            ],
            [
                {
                    "address": "Bob",
                    "amount": 100
                }
            ]
        )

    def test_valid_structure(self):
        tx = self.create_transaction()
        self.assertTrue(tx.validate_structure())

    def test_invalid_type(self):
        tx = self.create_transaction()
        tx.type = "unknown"

        with self.assertRaises(ValueError):
            tx.validate_structure()

    def test_invalid_input(self):
        tx = self.create_transaction()
        tx.inputs = [{"transaction_id": "", "output_number": 0}]

        with self.assertRaises(ValueError):
            tx.validate_structure()

    def test_invalid_output(self):
        tx = self.create_transaction()
        tx.outputs = [{"address": "Bob", "amount": -10}]

        with self.assertRaises(ValueError):
            tx.validate_structure()

    def test_calculate_hash(self):
        tx = self.create_transaction()
        transaction_id = tx.calculate_hash()

        self.assertEqual(len(transaction_id), 64)

    def test_sign_and_verify(self):
        tx = self.create_transaction()
        tx.sign(self.account["private_key"])

        self.assertTrue(
            tx.verify(self.account["public_key"])
        )

    def test_modified_transaction(self):
        tx = self.create_transaction()
        tx.sign(self.account["private_key"])
        tx.outputs[0]["amount"] = 200

        self.assertFalse(
            tx.verify(self.account["public_key"])
        )


if __name__ == "__main__":
    unittest.main()