from merkle_tree import build_merkle_tree

def verify_block(block):
    tree = build_merkle_tree(block.records)
    calculated_root = tree[-1][0]

    if calculated_root != block.merkle_root:
        return False

    if block.index > 0:
        if not block.calculate_hash().startswith("00"):
            return False

    return True


