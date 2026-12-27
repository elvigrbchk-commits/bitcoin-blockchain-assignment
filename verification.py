from merkle_tree import build_merkle_tree
from account import generate_address


def verify_block(block):
    tree = build_merkle_tree(block.records)
    calculated_root = tree[-1][0]

    if calculated_root != block.merkle_root:
        return False

    if block.index == 0:
        return True

    if block.signature is None:
        return False

    if block.validator_public_key is None:
        return False

    # Check that the public key belongs to the block miner
    validator_address = generate_address(block.validator_public_key)

    if validator_address != block.miner:
        return False

    return block.verify_signature()


def verify_blockchain(blockchain):
    blockchain.load()

    if not blockchain.blocks:
        return False

    if blockchain.blocks[0].index != 0:
        return False

    for i, block in enumerate(blockchain.blocks):
        if not verify_block(block):
            return False

        if i > 0:
            previous_block = blockchain.blocks[i - 1]

            if block.previous_hash != previous_block.calculate_hash():
                return False

            if block.index != previous_block.index + 1:
                return False

    return True
