from hash_function import sha256


class Block:
    def __init__(self, index, timestamp, previous_hash,
                 merkle_root, miner, nonce, records):

        self.index = index
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.merkle_root = merkle_root
        self.miner = miner
        self.nonce = nonce
        self.records = records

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
