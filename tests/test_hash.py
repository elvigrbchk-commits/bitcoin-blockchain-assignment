import unittest

from hash_function import sha256

class TestSHA256(unittest.TestCase):

    def test_empty_string(self):
        self.assertEqual(
            sha256(""),
            "e3b0c44298fc1c149afbf4c8996fb924"
            "27ae41e4649b934ca495991b7852b855"
        )

    def test_abc(self):
        self.assertEqual(
            sha256("abc"),
            "ba7816bf8f01cfea414140de5dae2223"
            "b00361a396177a9cb410ff61f20015ad"
        )

    def test_hello(self):
        self.assertEqual(
            sha256("hello"),
            "2cf24dba5fb0a30e26e83b2ac5b9e29e"
            "1b161e5c1fa7425e73043362938b9824"
        )

    def test_bytes_input(self):
        self.assertEqual(sha256(b"abc"), sha256("abc"))

    def test_invalid_input(self):
        with self.assertRaises(TypeError):
            sha256(123)


if __name__ == "__main__":
    unittest.main()
