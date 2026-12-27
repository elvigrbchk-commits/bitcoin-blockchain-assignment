import json
from pathlib import Path


WALLET_DIR = Path("wallets")


def save_wallet(account):
    WALLET_DIR.mkdir(exist_ok=True)

    wallet_data = {
        "name": account["name"],
        "address": account["address"],
        "public_key": list(account["public_key"]),
        "private_key": list(account["private_key"])
    }

    wallet_path = WALLET_DIR / f"{account['address']}.json"

    with wallet_path.open("w", encoding="utf-8") as file:
        json.dump(wallet_data, file, indent=4)

    return wallet_path
def load_wallet(address):
    wallet_path = WALLET_DIR / f"{address}.json"

    if not wallet_path.exists():
        raise FileNotFoundError("Wallet not found")

    with wallet_path.open("r", encoding="utf-8") as file:
        wallet_data = json.load(file)

    wallet_data["public_key"] = tuple(wallet_data["public_key"])
    wallet_data["private_key"] = tuple(wallet_data["private_key"])

    return wallet_data