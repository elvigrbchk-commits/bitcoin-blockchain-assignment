from rsa import generate_keys
from hash_function import sha256

def create_account_artificial(name):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Account name cannot be empty")

    public_key, private_key = generate_keys(512)
    address = generate_address_artificial(public_key)

    account = {
        "name": name.strip(),
        "address": address,
        "public_key": public_key,
        "private_key": private_key
    }
    

    return account

def generate_address_artificial(public_key):
    e, n = public_key

    public_key_data = f"{e}:{n}"
    address = sha256(public_key_data)

    return address
