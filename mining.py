import time

from block import Block
from merkle_tree import build_merkle_tree


def mine_block(blockchain):
    blockchain.load()

    records = blockchain.pending_records.copy()
    records.insert(0, f"{blockchain.miner}: 50")

    tree = build_merkle_tree(records)
    merkle_root = tree[-1][0]

    previous_block = blockchain.blocks[-1]

    block = Block(
        previous_block.index + 1,
        int(time.time()),
        previous_block.calculate_hash(),
        merkle_root,
        blockchain.miner,
        0,
        records
    )

    while True:
        block_hash = block.calculate_hash()

        if block_hash.startswith("00"):
            break

        block.nonce += 1

    blockchain.blocks.append(block)
    blockchain.pending_records = []
    blockchain.save()

    return block
