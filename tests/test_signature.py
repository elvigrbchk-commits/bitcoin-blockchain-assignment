import unittest

from rsa import generate_keys
from digital_signature import sign_message, verify_signature


class TestDigitalSignature(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.public_key, cls.private_key = generate_keys(512)

    def test_sign_message(self):
        message = "Hello Blockchain"

        signature = sign_message(message, self.private_key)

        self.assertIsInstance(signature, int)
        self.assertGreaterEqual(signature, 0)
        self.assertLess(signature, self.public_key[1])

    def test_valid_signature(self):
        message = "Hello Blockchain"

        signature = sign_message(message, self.private_key)

        self.assertTrue(
            verify_signature(message, signature, self.public_key)
        )

    def test_modified_message(self):
        message = "Hello Blockchain"
        signature = sign_message(message, self.private_key)

        self.assertFalse(
            verify_signature("Hello World", signature, self.public_key)
        )

    def test_invalid_signature(self):
        message = "Hello Blockchain"
        signature = sign_message(message, self.private_key)

        self.assertFalse(
            verify_signature(message, signature + 1, self.public_key)
        )

    def test_invalid_signature_type(self):
        self.assertFalse(
            verify_signature("Hello", "invalid", self.public_key)
        )


if __name__ == "__main__":
    unittest.main()
