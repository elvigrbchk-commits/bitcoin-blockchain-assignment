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
        signature=None
    ):
        self.index = index
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.merkle_root = merkle_root
        self.miner = miner
        self.nonce = nonce
        self.records = records
        self.signature = signature

    def get_header(self):
        header = (
            str(self.index)
            + str(self.timestamp)
            + self.previous_hash
            + self.merkle_root
            + self.miner
            + str(self.nonce)
        )

        return header

    def calculate_hash(self):
        return sha256(self.get_header())

    def sign_block(self, private_key):
        block_hash = self.calculate_hash()

        self.signature = sign_message(
            block_hash,
            private_key
        )

        return self.signature

    def verify_signature(self, public_key):
        if self.signature is None:
            return False

        block_hash = self.calculate_hash()

        return verify_signature(
            block_hash,
            self.signature,
            public_key
        )
