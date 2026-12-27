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

class UTXOSet:

    def __init__(self):
        self.utxos = {}

    def add_utxo(self, utxo):
        if not isinstance(utxo, UTXO):
            raise TypeError("Expected a UTXO object")

        utxo_id = utxo.get_id()

        if utxo_id in self.utxos:
            raise ValueError("UTXO already exists")

        self.utxos[utxo_id] = utxo

    def get_utxo(self, transaction_id, output_number):
        utxo_id = f"{transaction_id}:{output_number}"
        return self.utxos.get(utxo_id)

    def get_balance(self, address):
        return sum(
            utxo.amount
            for utxo in self.utxos.values()
            if utxo.address == address and not utxo.locked
        )
    def remove_utxo(self, transaction_id, output_number):
        utxo_id = f"{transaction_id}:{output_number}"

        if utxo_id not in self.utxos:
            raise ValueError("UTXO not found")

        return self.utxos.pop(utxo_id)
   
    def get_spendable_utxos(self, address):
        return [
            utxo
            for utxo in self.utxos.values()
            if utxo.is_spendable(address)
        ]
    def select_utxos(self, address, amount):
        if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
            raise ValueError("Amount must be a positive integer")

        selected = []
        total = 0

        for utxo in self.get_spendable_utxos(address):
            selected.append(utxo)
            total += utxo.amount

            if total >= amount:
                return selected

        raise ValueError("Insufficient funds")