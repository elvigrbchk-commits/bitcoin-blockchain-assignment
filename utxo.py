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

    def get_stake(self, address):
        return sum(
            utxo.amount
            for utxo in self.utxos.values()
            if utxo.address == address and utxo.locked
        )

    def get_validators(self):
        stakes = {}

        for utxo in self.utxos.values():
            if utxo.locked:
                stakes[utxo.address] = (
                    stakes.get(utxo.address, 0) + utxo.amount
                )

        return stakes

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
        if (
            not isinstance(amount, int)
            or isinstance(amount, bool)
            or amount <= 0
        ):
            raise ValueError("Amount must be a positive integer")

        selected = []
        total = 0

        for utxo in self.get_spendable_utxos(address):
            selected.append(utxo)
            total += utxo.amount

            if total >= amount:
                return selected

        raise ValueError("Insufficient funds")

    def create_change_output(self, address, input_total, amount, fee=0):
        if not isinstance(address, str) or not address:
            raise ValueError("Address cannot be empty")

        values = (input_total, amount, fee)

        if any(
            not isinstance(value, int) or isinstance(value, bool)
            for value in values
        ):
            raise ValueError("Amounts must be integers")

        if input_total <= 0 or amount <= 0 or fee < 0:
            raise ValueError("Invalid transaction amounts")

        change = input_total - amount - fee

        if change < 0:
            raise ValueError("Insufficient funds")

        if change == 0:
            return None

        return {
            "address": address,
            "amount": change
        }

    def create_transaction_outputs(
        self,
        sender_address,
        recipient_address,
        amount,
        fee=0
    ):
        if not isinstance(recipient_address, str) or not recipient_address:
            raise ValueError("Recipient address cannot be empty")

        selected_utxos = self.select_utxos(
            sender_address,
            amount + fee
        )

        input_total = sum(
            utxo.amount for utxo in selected_utxos
        )

        outputs = [
            {
                "address": recipient_address,
                "amount": amount
            }
        ]

        change_output = self.create_change_output(
            sender_address,
            input_total,
            amount,
            fee
        )

        if change_output is not None:
            outputs.append(change_output)

        inputs = [
            {
                "transaction_id": utxo.transaction_id,
                "output_number": utxo.output_number
            }
            for utxo in selected_utxos
        ]

        return inputs, outputs

    def apply_transaction(self, transaction, public_key):
        from digital_signature import verify_signature
        from account import generate_address

        transaction.validate_structure()

        if transaction.type not in {"transfer", "stake", "unstake"}:
            raise ValueError("Unsupported transaction type")

        if not transaction.inputs:
            raise ValueError("Transaction must have at least one input")

        if transaction.signature is None:
            raise ValueError("Transaction is not signed")

        transaction_id = transaction.calculate_hash()

        if not verify_signature(
            transaction_id,
            transaction.signature,
            public_key
        ):
            raise ValueError("Invalid transaction signature")

        sender_address = generate_address(public_key)

        input_ids = [
            (
                item["transaction_id"],
                item["output_number"]
            )
            for item in transaction.inputs
        ]

        if len(input_ids) != len(set(input_ids)):
            raise ValueError("Duplicate transaction inputs")

        input_utxos = []

        for input_data in transaction.inputs:
            utxo = self.get_utxo(
                input_data["transaction_id"],
                input_data["output_number"]
            )

            if utxo is None:
                raise ValueError("Input UTXO not found")

            if utxo.address != sender_address:
                raise ValueError("Input does not belong to sender")

            if transaction.type == "transfer" and utxo.locked:
                raise ValueError("Cannot spend locked UTXO")

            if transaction.type == "stake" and utxo.locked:
                raise ValueError("Cannot stake already locked UTXO")

            if transaction.type == "unstake" and not utxo.locked:
                raise ValueError("Cannot unstake unlocked UTXO")

            input_utxos.append(utxo)

        input_total = sum(utxo.amount for utxo in input_utxos)

        output_total = sum(
            output["amount"] for output in transaction.outputs
        )

        if output_total + transaction.fee > input_total:
            raise ValueError("Insufficient input amount")

        if transaction.type == "transfer":
            if any(output.get("locked", False) for output in transaction.outputs):
                raise ValueError("Transfer outputs cannot be locked")

        elif transaction.type == "stake":
            locked_outputs = [
                output
                for output in transaction.outputs
                if output.get("locked", False)
            ]

            if not locked_outputs:
                raise ValueError("Stake must contain a locked output")

            if any(
                output["address"] != sender_address
                for output in transaction.outputs
            ):
                raise ValueError("Stake outputs must belong to the validator")

        elif transaction.type == "unstake":
            if any(output.get("locked", False) for output in transaction.outputs):
                raise ValueError("Unstake outputs must be unlocked")

            if any(
                output["address"] != sender_address
                for output in transaction.outputs
            ):
                raise ValueError("Unstake outputs must belong to the validator")

        new_utxos = []

        for index, output in enumerate(transaction.outputs):
            new_utxo = UTXO(
                transaction_id,
                index,
                output["address"],
                output["amount"],
                output.get("locked", False)
            )

            if new_utxo.get_id() in self.utxos:
                raise ValueError("UTXO already exists")

            new_utxos.append(new_utxo)

        # Update the UTXO set only after all validations pass.
        for utxo in input_utxos:
            self.remove_utxo(
                utxo.transaction_id,
                utxo.output_number
            )

        for utxo in new_utxos:
            self.add_utxo(utxo)

        return True
