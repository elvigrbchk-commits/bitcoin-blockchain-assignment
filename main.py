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
    miner = input("Enter miner name: ")
    blockchain = Blockchain(miner)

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