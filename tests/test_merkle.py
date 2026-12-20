import unittest

from merkle_tree import (
    build_merkle_tree,
    get_merkle_proof,
    verify_merkle_proof
)

class TestMerkleTree(unittest.TestCase):

    def setUp(self):
        self.records = ["Alice -> Bob: 10", "Bob -> John: 5", "John -> Alice: 3"]
        self.tree = build_merkle_tree(self.records)
        self.root = self.tree[-1][0]

    def test_tree_creation(self):
        self.assertEqual(len(self.tree[0]), 3)
        self.assertEqual(len(self.root), 64)

    def test_single_record(self):
        tree = build_merkle_tree(["Alice -> Bob: 10"])
        self.assertEqual(len(tree), 1)

    def test_odd_number_of_records(self):
        self.assertEqual(len(self.tree[1]), 2)

    def test_valid_proof(self):
        proof = get_merkle_proof(self.tree, 0)
        result = verify_merkle_proof(
            self.records[0], proof, self.root
        )
        self.assertTrue(result)

    def test_invalid_record(self):
        proof = get_merkle_proof(self.tree, 0)
        result = verify_merkle_proof(
            "Alice -> Bob: 999", proof, self.root
        )
        self.assertFalse(result)

    def test_empty_records(self):
        with self.assertRaises(ValueError):
            build_merkle_tree([])


if __name__ == "__main__":
    unittest.main()
