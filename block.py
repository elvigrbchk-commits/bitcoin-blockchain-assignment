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
        pass

    def calculate_hash(self):
        pass