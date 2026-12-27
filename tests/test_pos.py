import unittest
from unittest.mock import patch

from pos import select_validator
from utxo import UTXO, UTXOSet


class TestProofOfStake(unittest.TestCase):

    def setUp(self):
        self.utxo_set = UTXOSet()

        self.utxo_set.add_utxo(
            UTXO("tx1", 0, "validator_A", 50, True)
        )

        self.utxo_set.add_utxo(
            UTXO("tx2", 0, "validator_B", 30, True)
        )

        self.utxo_set.add_utxo(
            UTXO("tx3", 0, "validator_C", 20, True)
        )

    @patch("pos.secrets.randbelow", return_value=0)
    def test_select_first_validator(self, mock_random):
        result = select_validator(self.utxo_set)

        self.assertEqual(result, "validator_A")
        mock_random.assert_called_once_with(100)

    @patch("pos.secrets.randbelow", return_value=50)
    def test_select_second_validator(self, mock_random):
        result = select_validator(self.utxo_set)

        self.assertEqual(result, "validator_B")

    @patch("pos.secrets.randbelow", return_value=80)
    def test_select_third_validator(self, mock_random):
        result = select_validator(self.utxo_set)

        self.assertEqual(result, "validator_C")

    def test_no_validators(self):
        empty_set = UTXOSet()

        with self.assertRaises(ValueError):
            select_validator(empty_set)

    def test_unlocked_utxos_are_not_counted(self):
        self.utxo_set.add_utxo(
            UTXO("tx4", 0, "validator_D", 1000, False)
        )

        validators = self.utxo_set.get_validators()

        self.assertNotIn("validator_D", validators)
        self.assertEqual(sum(validators.values()), 100)


if __name__ == "__main__":
    unittest.main()
