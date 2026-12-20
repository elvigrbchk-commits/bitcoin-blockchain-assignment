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
    