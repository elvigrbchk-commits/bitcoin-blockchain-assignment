from hash_function import sha256
def build_merkle_tree(records):
    if not records:
        raise ValueError("Records cannot be empty")

    current_level = [sha256(record) for record in records]
    tree = [current_level]

    while len(current_level) > 1:
        next_level = []
        for i in range(0, len(current_level), 2):
            left = current_level[i]

            if i + 1 < len(current_level):
                right = current_level[i + 1]
            else:
                right = left

            next_level.append(sha256(left + right))

        current_level = next_level
        tree.append(current_level)

    return tree
def get_merkle_proof(tree, index):
    if not tree or index < 0 or index >= len(tree[0]):
        raise ValueError("Invalid record index")

    proof = []

    for level in tree[:-1]:
        if index % 2 == 0:
            sibling_index = index + 1
            side = "right"
        else:
            sibling_index = index - 1
            side = "left"

        if sibling_index >= len(level):
            sibling_index = index

        proof.append((level[sibling_index], side))
        index //= 2

    return proof
def verify_merkle_proof(record, proof, merkle_root):
    current_hash = sha256(record)

    for sibling_hash, side in proof:
        if side == "left":
            current_hash = sha256(sibling_hash + current_hash)
        else:
            current_hash = sha256(current_hash + sibling_hash)

    return current_hash == merkle_root