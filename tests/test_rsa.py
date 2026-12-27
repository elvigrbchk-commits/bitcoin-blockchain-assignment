import unittest

from rsa import (
    gcd,
    modular_inverse,
    modular_exponentiation,
    is_prime,
    generate_prime,
    generate_keys,
    encrypt,
    decrypt
)


class TestRSA(unittest.TestCase):

    def test_gcd(self):
        self.assertEqual(gcd(48, 18), 6)

    def test_modular_inverse(self):
        self.assertEqual(modular_inverse(17, 3120), 2753)

    def test_modular_exponentiation(self):
        self.assertEqual(
            modular_exponentiation(65, 17, 3233),
            2790
        )

    def test_is_prime(self):
        self.assertTrue(is_prime(61))
        self.assertTrue(is_prime(53))
        self.assertFalse(is_prime(15))
        self.assertFalse(is_prime(1))

    def test_generate_prime(self):
        prime = generate_prime(32)

        self.assertEqual(prime.bit_length(), 32)
        self.assertTrue(is_prime(prime))

    def test_rsa_example(self):
        public_key = (17, 3233)
        private_key = (2753, 3233)

        encrypted = encrypt(65, public_key)
        decrypted = decrypt(encrypted, private_key)

        self.assertEqual(encrypted, 2790)
        self.assertEqual(decrypted, 65)

    def test_generated_keys(self):
        public_key, private_key = generate_keys(512)

        self.assertEqual(public_key[1], private_key[1])
        self.assertGreaterEqual(public_key[1].bit_length(), 512)

        message = 12345
        encrypted = encrypt(message, public_key)
        decrypted = decrypt(encrypted, private_key)

        self.assertEqual(decrypted, message)

    def test_invalid_message(self):
        public_key = (17, 3233)

        with self.assertRaises(ValueError):
            encrypt(3233, public_key)

        with self.assertRaises(TypeError):
            encrypt("Hello", public_key)


if __name__ == "__main__":
    unittest.main()
