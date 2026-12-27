from hash_function import sha256
from digital_signature import sign_message, verify_signature


class Block:

    def __init__(
        self,
        index,
        timestamp,
        previous_hash,
        merkle_root,
        miner,
        nonce,
        records,
        signature=None,
        validator_public_key=None
    ):
        self.index = index
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.merkle_root = merkle_root
        self.miner = miner
        self.nonce = nonce
        self.records = records
        self.signature = signature
        self.validator_public_key = (
            tuple(validator_public_key)
            if validator_public_key is not None
            else None
        )

    def get_header(self):
        public_key_data = ""

        if self.validator_public_key is not None:
            public_key_data = (
                str(self.validator_public_key[0])
                + ":"
                + str(self.validator_public_key[1])
            )

        return (
            str(self.index)
            + str(self.timestamp)
            + self.previous_hash
            + self.merkle_root
            + self.miner
            + str(self.nonce)
            + public_key_data
        )

    def calculate_hash(self):
        return sha256(self.get_header())

    def sign_block(self, private_key, public_key=None):
        if public_key is not None:
            self.validator_public_key = tuple(public_key)

        block_hash = self.calculate_hash()

        self.signature = sign_message(
            block_hash,
            private_key
        )

        return self.signature

    def verify_signature(self, public_key=None):
        if self.signature is None:
            return False

        key = public_key

        if key is None:
            key = self.validator_public_key

        if key is None:
            return False

        key = tuple(key)

        if (
            self.validator_public_key is not None
            and key != self.validator_public_key
        ):
            return False

        block_hash = self.calculate_hash()

        return verify_signature(
            block_hash,
            self.signature,
            key
        )
