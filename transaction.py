import time
from hash_function import sha256


class Transaction:

    def __init__(
        self,
        transaction_type,
        inputs,
        outputs,
        note="",
        fee=0
    ):
        if not isinstance(fee, int) or isinstance(fee, bool) or fee < 0:
            raise ValueError("Fee must be a non-negative integer")

        self.type = transaction_type
        self.inputs = inputs
        self.outputs = outputs
        self.note = note
        self.fee = fee
        self.timestamp = time.time()
        self.signature = None
        self.transaction_id = None

    def to_dict(self):
        return {
            "type": self.type,
            "inputs": self.inputs,
            "outputs": self.outputs,
            "note": self.note,
            "fee": self.fee,
            "timestamp": self.timestamp
        }

    def calculate_hash(self):
        transaction_data = str(self.to_dict())
        self.transaction_id = sha256(transaction_data)
        return self.transaction_id

    def validate_structure(self):
        valid_types = {
            "faucet",
            "reward",
            "transfer",
            "stake",
            "unstake",
            "genesis"
        }

        if self.type not in valid_types:
            raise ValueError("Invalid transaction type")

        if not isinstance(self.inputs, list):
            raise ValueError("Inputs must be a list")

        if not isinstance(self.outputs, list) or not self.outputs:
            raise ValueError("Outputs must be a non-empty list")

        if not isinstance(self.note, str):
            raise ValueError("Note must be a string")

        if (
            not isinstance(self.fee, int)
            or isinstance(self.fee, bool)
            or self.fee < 0
        ):
            raise ValueError("Fee must be a non-negative integer")

        for input_data in self.inputs:
            if not isinstance(input_data, dict):
                raise ValueError("Each input must be a dictionary")

            transaction_id = input_data.get("transaction_id")
            output_number = input_data.get("output_number")

            if not isinstance(transaction_id, str) or not transaction_id:
                raise ValueError("Input transaction ID cannot be empty")

            if (
                not isinstance(output_number, int)
                or isinstance(output_number, bool)
                or output_number < 0
            ):
                raise ValueError(
                    "Output number must be a non-negative integer"
                )

        for output in self.outputs:
            if not isinstance(output, dict):
                raise ValueError("Each output must be a dictionary")

            address = output.get("address")
            amount = output.get("amount")

            if not isinstance(address, str) or not address:
                raise ValueError("Output address cannot be empty")

            if (
                not isinstance(amount, int)
                or isinstance(amount, bool)
                or amount <= 0
            ):
                raise ValueError(
                    "Output amount must be a positive integer"
                )

            if "locked" in output and not isinstance(output["locked"], bool):
                raise ValueError("Locked must be a boolean")

        return True

    def sign(self, private_key):
        self.calculate_hash()

        from digital_signature import sign_message

        self.signature = sign_message(
            self.transaction_id,
            private_key
        )

        return self.signature

    def verify(self, public_key):
        if self.signature is None:
            return False

        self.calculate_hash()

        from digital_signature import verify_signature

        return verify_signature(
            self.transaction_id,
            self.signature,
            public_key
        )
