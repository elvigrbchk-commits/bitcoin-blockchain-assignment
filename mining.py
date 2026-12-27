import time
import json
from transaction import Transaction
from block import Block
from merkle_tree import build_merkle_tree
from pos import select_validator
from wallet import load_wallet
from account import generate_address
from utxo import UTXO


BLOCK_REWARD = 10

def process_faucet_records(blockchain, records):
    faucet_utxos = []
    processed_addresses = set()

    for record in records:
        try:
            data = json.loads(record)
        except (json.JSONDecodeError, TypeError):
            continue

        if not isinstance(data, dict):
            continue

        if data.get("record_type") != "transaction":
            continue

        try:
            transaction_data = data["transaction"]

            transaction = Transaction(
                transaction_type=transaction_data["type"],
                inputs=transaction_data["inputs"],
                outputs=transaction_data["outputs"],
                note=transaction_data["note"],
                fee=transaction_data["fee"]
            )

            transaction.timestamp = transaction_data["timestamp"]
            transaction.validate_structure()

            if transaction.type != "faucet":
                raise ValueError("Invalid transaction type")

            if transaction.inputs:
                raise ValueError("Faucet transaction cannot have inputs")

            if transaction.fee != 0:
                raise ValueError("Faucet transaction cannot have a fee")

            if len(transaction.outputs) != 1:
                raise ValueError("Invalid Faucet outputs")

            output = transaction.outputs[0]
            address = output["address"]

            if output["amount"] != 100:
                raise ValueError("Invalid Faucet amount")

            if transaction.note != "Faucet: 100 coins":
                raise ValueError("Invalid Faucet note")

            if address not in blockchain.faucet_addresses:
                raise ValueError("Unknown Faucet address")

            if address in processed_addresses:
                raise ValueError("Duplicate Faucet transaction")

            calculated_id = transaction.calculate_hash()

            if calculated_id != data["transaction_id"]:
                raise ValueError("Invalid Faucet transaction ID")

            faucet_utxo = UTXO(
                transaction_id=calculated_id,
                output_number=0,
                address=address,
                amount=100
            )

            if faucet_utxo.get_id() in blockchain.utxo_set.utxos:
                raise ValueError("Faucet UTXO already exists")

            faucet_utxos.append(faucet_utxo)
            processed_addresses.add(address)

        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(
                f"Invalid Faucet transaction record: {error}"
            ) from error

    return faucet_utxos

def mine_block(blockchain):
    blockchain.load()

    validator_address = select_validator(blockchain.utxo_set)

    wallet = load_wallet(validator_address)

    if wallet["address"] != validator_address:
        raise ValueError("Wallet address does not match validator address")

    if generate_address(wallet["public_key"]) != validator_address:
        raise ValueError("Invalid validator public key")

    records = blockchain.pending_records.copy()

    faucet_utxos = process_faucet_records(
        blockchain,
        records
    )

    records.insert(
        0,
        f"Block reward: {BLOCK_REWARD} to {validator_address}"
    )

    tree = build_merkle_tree(records)
    merkle_root = tree[-1][0]

    previous_block = blockchain.blocks[-1]

    block = Block(
        index=previous_block.index + 1,
        timestamp=int(time.time()),
        previous_hash=previous_block.calculate_hash(),
        merkle_root=merkle_root,
        miner=validator_address,
        nonce=0,
        records=records
    )

    block.sign_block(
        wallet["private_key"],
        wallet["public_key"]
    )

    if not block.verify_signature():
        raise ValueError("Block signature verification failed")

    block_hash = block.calculate_hash()

    reward_utxo = UTXO(
        transaction_id=block_hash,
        output_number=0,
        address=validator_address,
        amount=BLOCK_REWARD
    )

    blockchain.utxo_set.add_utxo(reward_utxo)

    for faucet_utxo in faucet_utxos:
        blockchain.utxo_set.add_utxo(faucet_utxo)

    blockchain.blocks.append(block)
    blockchain.pending_records = []
    blockchain.save()

    return block
