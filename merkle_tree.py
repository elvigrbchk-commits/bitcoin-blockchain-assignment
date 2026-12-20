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