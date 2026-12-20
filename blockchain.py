import json
import os
import time

from block import Block
from merkle_tree import build_merkle_tree_artificial


class Blockchain:
    def __init__(self, miner, file_name="chain.json"):
        self.miner = miner
        self.file_name = file_name
        self.blocks = []
        self.pending_records = []
        self.load()
    def save(self):
        data = {
            "blocks": [
                {
                    "index": block.index,
                    "timestamp": block.timestamp,
                    "previous_hash": block.previous_hash,
                    "merkle_root": block.merkle_root,
                    "miner": block.miner,
                    "nonce": block.nonce,
                    "records": block.records
                }
                for block in self.blocks
            ],
            "pending_records": self.pending_records
        }
        with open(self.file_name, "w") as file:
            json.dump(data, file, indent=4)
