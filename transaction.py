from hash_function import sha256


class Transaction:

    def __init__(self, sender, recipient, amount, fee=0):
        if not isinstance(sender, str) or not sender:
            raise ValueError("Sender cannot be empty")

        if not isinstance(recipient, str) or not recipient:
            raise ValueError("Recipient cannot be empty")

        if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
            raise ValueError("Amount must be a positive integer")

        if not isinstance(fee, int) or isinstance(fee, bool) or fee < 0:
            raise ValueError("Fee cannot be negative")

        self.sender = sender
        self.recipient = recipient
        self.amount = amount
        self.fee = fee
        self.signature = None
        self.transaction_id = None

    def to_dict(self):
        return {
            "sender": self.sender,
            "recipient": self.recipient,
            "amount": self.amount,
            "fee": self.fee
        }

    def calculate_hash(self):
        transaction_data = (
            f"{self.sender}|{self.recipient}|"
            f"{self.amount}|{self.fee}"
        )

        self.transaction_id = sha256(transaction_data)
        return self.transaction_id
    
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

        from digital_signature import verify_signature

        self.calculate_hash()

        return verify_signature(
            self.transaction_id,
            self.signature,
            public_key
        )