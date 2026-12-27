import json
from pathlib import Path


WALLET_DIR = Path("wallets")


def save_wallet_artificial(account):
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
