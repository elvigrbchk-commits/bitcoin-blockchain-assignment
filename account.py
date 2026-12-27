from rsa import generate_keys


def create_account_artificial(name):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Account name cannot be empty")

    public_key, private_key = generate_keys(512)

    account = {
        "name": name.strip(),
        "public_key": public_key,
        "private_key": private_key
    }

    return account
