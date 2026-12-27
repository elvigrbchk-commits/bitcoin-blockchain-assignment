from account import create_account
from wallet import save_wallet
from blockchain import Blockchain
from mining import mine_block
from verification import verify_blockchain


def display_blocks(blockchain):
    blockchain.load()

    for block in blockchain.blocks:
        print("\nBlock:", block.index)
        print("Timestamp:", block.timestamp)
        print("Miner:", block.miner)
        print("Previous hash:", block.previous_hash)
        print("Merkle root:", block.merkle_root)
        print("Nonce:", block.nonce)
        print("Hash:", block.calculate_hash())
        print("Records:", block.records)


def main():
    miner = input("Enter validator name: ")

    account = create_account(miner)
    wallet_path = save_wallet(account)

    print("\nWallet created successfully.")
    print("Validator:", account["name"])
    print("Wallet address:", account["address"])
    print("Wallet saved to:", wallet_path)

    blockchain = Blockchain(
        miner=account["name"],
        validator_address=account["address"]
    )

    print(
        "Genesis balance:",
        blockchain.utxo_set.get_balance(account["address"])
    )

    try:
        blockchain.request_faucet(account["address"])
        print("Faucet request added. Mine a block to receive 100 coins.")
    except ValueError as error:
        print("Faucet:", error)

    print(
        "Available balance:",
        blockchain.utxo_set.get_balance(account["address"])
    )

    print(
        "Locked stake:",
        blockchain.utxo_set.get_stake(account["address"])
    )

    while True:
        print("\nBLOCKCHAIN MENU")
        print("1. Add transaction")
        print("2. Mine block")
        print("3. Display blockchain")
        print("4. Verify blockchain")
        print("5. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            record = input("Enter transaction: ")
            blockchain.add_record(record)
            print("Transaction added.")

        elif choice == "2":
            if not blockchain.pending_records:
                print("No pending transactions.")
                continue

            block = mine_block(blockchain)
            print("Block mined successfully!")
            print("Block number:", block.index)
            print("Nonce:", block.nonce)
            print("Hash:", block.calculate_hash())

        elif choice == "3":
            display_blocks(blockchain)

        elif choice == "4":
            if verify_blockchain(blockchain):
                print("Blockchain is valid.")
            else:
                print("Blockchain verification failed.")

        elif choice == "5":
            print("Exiting...")
            break

        else:
            print("Invalid option. Try again.")


if __name__ == "__main__":
    main()
