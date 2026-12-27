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
