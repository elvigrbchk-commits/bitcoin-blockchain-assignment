import json
import os
import time

from block import Block
from merkle_tree import build_merkle_tree
from utxo import UTXO, UTXOSet
from transaction import Transaction


class Blockchain:

    def __init__(
        self,
        miner,
        file_name="chain.json",
        validator_address=None
    ):
        self.miner = miner
        self.validator_address = validator_address or miner
        self.file_name = file_name
        self.blocks = []
        self.pending_records = []
        self.utxo_set = UTXOSet()
        self.faucet_addresses = set()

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
                    "records": block.records,
                    "signature": block.signature,
                    "validator_public_key": (
                        list(block.validator_public_key)
                        if block.validator_public_key is not None
                        else None
                    )
                }
                for block in self.blocks
            ],
            "pending_records": self.pending_records,
            "faucet_addresses": list(self.faucet_addresses),
            "utxos": [
                utxo.to_dict()
                for utxo in self.utxo_set.utxos.values()
            ]
        }

        with open(self.file_name, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def load(self):
        if not os.path.exists(self.file_name):
            self.create_genesis_block()
            return

        with open(self.file_name, "r", encoding="utf-8") as file:
            data = json.load(file)

        self.pending_records = data.get("pending_records", [])
        self.faucet_addresses = set(
            data.get("faucet_addresses", [])
        )

        self.blocks = [
            Block(
                item["index"],
                item["timestamp"],
                item["previous_hash"],
                item["merkle_root"],
                item["miner"],
                item["nonce"],
                item["records"],
                item.get("signature"),
                item.get("validator_public_key")
            )
            for item in data.get("blocks", [])
        ]

        self.utxo_set = UTXOSet()

        for item in data.get("utxos", []):
            self.utxo_set.add_utxo(
                UTXO(
                    item["transaction_id"],
                    item["output_number"],
                    item["address"],
                    item["amount"],
                    item.get("locked", False)
                )
            )

        if not self.blocks:
            self.create_genesis_block()

    def create_genesis_block(self):
        records = [
            "Genesis Block",
            (
                "Genesis transaction: 50 locked coins "
                f"to {self.validator_address}"
            )
        ]

        tree = build_merkle_tree(records)
        merkle_root = tree[-1][0]

        genesis = Block(
            0,
            int(time.time()),
            "0" * 64,
            merkle_root,
            self.miner,
            0,
            records
        )

        self.blocks.append(genesis)

        genesis_utxo = UTXO(
            genesis.calculate_hash(),
            0,
            self.validator_address,
            50,
            locked=True
        )

        self.utxo_set.add_utxo(genesis_utxo)
        self.save()

    def request_faucet(self, address):
        self.load()

        if not isinstance(address, str) or not address:
            raise ValueError("Invalid wallet address")

        if address in self.faucet_addresses:
            raise ValueError(
                "This address has already received Faucet coins"
            )

        transaction = Transaction(
            transaction_type="faucet",
            inputs=[],
            outputs=[
                {
                    "address": address,
                    "amount": 100
                }
            ],
            note="Faucet: 100 coins"
        )

        transaction.validate_structure()
        transaction_id = transaction.calculate_hash()

        # Store the complete transaction data
        faucet_record = {
            "record_type": "transaction",
            "transaction": transaction.to_dict(),
            "transaction_id": transaction_id
        }

        self.faucet_addresses.add(address)

        self.pending_records.append(
            json.dumps(faucet_record, sort_keys=True)
        )

        self.save()

        return transaction

    def add_record(self, record):
        self.load()
        self.pending_records.append(record)
        self.save()

    def get_latest_block(self):
        self.load()
        return self.blocks[-1]
