from hash_function import sha256
from rsa import modular_exponentiation


def sign_message(message, private_key):
    d, n = private_key

    message_hash = int(sha256(message), 16)
    message_hash %= n

    signature = modular_exponentiation(
        message_hash,
        d,
        n
    )

    return signature

def verify_signature(message, signature, public_key):
    e, n = public_key

    if not isinstance(signature, int) or isinstance(signature, bool):
        return False

    if not 0 <= signature < n:
        return False

    message_hash = int(sha256(message), 16)
    message_hash %= n

    decrypted_hash = modular_exponentiation(
        signature,
        e,
        n
    )

    return decrypted_hash == message_hash
