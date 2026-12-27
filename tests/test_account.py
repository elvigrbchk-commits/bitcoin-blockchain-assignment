import unittest

from account import create_account, generate_address


class TestAccount(unittest.TestCase):

    def test_create_account(self):
        account = create_account("Alice")

        self.assertEqual(account["name"], "Alice")
        self.assertIsInstance(account["address"], str)
        self.assertIsInstance(account["public_key"], tuple)
        self.assertIsInstance(account["private_key"], tuple)

    def test_empty_account_name(self):
        with self.assertRaises(ValueError):
            create_account("")

    def test_whitespace_account_name(self):
        with self.assertRaises(ValueError):
            create_account("   ")

    def test_generate_address(self):
        public_key = (17, 3233)

        address = generate_address(public_key)

        self.assertEqual(len(address), 64)
        self.assertEqual(address, generate_address(public_key))


if __name__ == "__main__":
    unittest.main()