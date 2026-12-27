import time
from hash_function import sha256


class Transaction:

    def __init__(
        self,
        transaction_type,
        inputs,
        outputs,
        note=""
    ):
        self.type = transaction_type
        self.inputs = inputs
        self.outputs = outputs
        self.note = note
        self.timestamp = time.time()
        self.signature = None
        self.transaction_id = None

    def to_dict(self):
        return {
            "type": self.type,
            "inputs": self.inputs,
            "outputs": self.outputs,
            "note": self.note,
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

        return True