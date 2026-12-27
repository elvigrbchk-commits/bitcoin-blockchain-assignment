import time

from block import Block
from merkle_tree import build_merkle_tree
from pos import select_validator
from wallet import load_wallet
from account import generate_address
from utxo import UTXO


BLOCK_REWARD = 10


def mine_block(blockchain):
    blockchain.load()

    validator_address = select_validator(blockchain.utxo_set)

    wallet = load_wallet(validator_address)

    if wallet["address"] != validator_address:
        raise ValueError("Wallet address does not match validator address")

    if generate_address(wallet["public_key"]) != validator_address:
        raise ValueError("Invalid validator public key")

    records = blockchain.pending_records.copy()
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

    reward_utxo = UTXO(
        transaction_id=block.calculate_hash(),
        output_number=0,
        address=validator_address,
        amount=BLOCK_REWARD
    )

    blockchain.utxo_set.add_utxo(reward_utxo)

    blockchain.blocks.append(block)
    blockchain.pending_records = []
    blockchain.save()

    return block
