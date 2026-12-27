class UTXO:

    def __init__(
        self,
        transaction_id,
        output_number,
        address,
        amount,
        locked=False
    ):
        if not isinstance(transaction_id, str) or not transaction_id:
            raise ValueError("Transaction ID cannot be empty")

        if (
            not isinstance(output_number, int)
            or isinstance(output_number, bool)
            or output_number < 0
        ):
            raise ValueError("Output number must be a non-negative integer")

        if not isinstance(address, str) or not address:
            raise ValueError("Address cannot be empty")

        if (
            not isinstance(amount, int)
            or isinstance(amount, bool)
            or amount <= 0
        ):
            raise ValueError("Amount must be a positive integer")

        if not isinstance(locked, bool):
            raise ValueError("Locked must be a boolean")

        self.transaction_id = transaction_id
        self.output_number = output_number
        self.address = address
        self.amount = amount
        self.locked = locked

    def to_dict(self):
        return {
            "transaction_id": self.transaction_id,
            "output_number": self.output_number,
            "address": self.address,
            "amount": self.amount,
            "locked": self.locked
        }
    def is_spendable(self, address):
        return (
            self.address == address
            and not self.locked
            and self.amount > 0
        )
    def get_id(self):
        return f"{self.transaction_id}:{self.output_number}"