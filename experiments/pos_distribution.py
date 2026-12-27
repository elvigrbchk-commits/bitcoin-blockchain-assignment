import sys
import tempfile
from pathlib import Path
from collections import Counter
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

import wallet
from account import create_account
from wallet import save_wallet
from blockchain import Blockchain
from mining import mine_block
from utxo import UTXO


BLOCKS_COUNT = 100

STAKE_DISTRIBUTION = {
    "Validator A": 60,
    "Validator B": 40
}


def run_experiment():
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)

        with patch.object(wallet, "WALLET_DIR", temp_path / "wallets"):

            validators = {}

            for name, stake in STAKE_DISTRIBUTION.items():
                account = create_account(name)
                save_wallet(account)

                validators[account["address"]] = {
                    "name": name,
                    "stake": stake
                }

            first_validator = next(iter(validators))

            blockchain = Blockchain(
                miner="InitialValidator",
                file_name=str(temp_path / "pos_chain.json"),
                validator_address=first_validator
            )

            for address, validator in validators.items():
                additional_stake = validator["stake"]

                if address == first_validator:
                    additional_stake -= 50

                if additional_stake > 0:
                    blockchain.utxo_set.add_utxo(
                        UTXO(
                            transaction_id=f"stake_{address}",
                            output_number=0,
                            address=address,
                            amount=additional_stake,
                            locked=True
                        )
                    )

            blockchain.save()

            block_counts = Counter()

            # Mine 100 blocks
            for _ in range(BLOCKS_COUNT):
                block = mine_block(blockchain)
                block_counts[block.miner] += 1

            total_stake = sum(
                validator["stake"]
                for validator in validators.values()
            )

            print("\nProof of Stake Distribution Experiment")
            print(f"Total blocks mined: {BLOCKS_COUNT}\n")

            print(
                f"{'Validator':<15}"
                f"{'Stake':<12}"
                f"{'Expected %':<15}"
                f"{'Blocks':<12}"
                f"{'Actual %':<12}"
            )

            print("-" * 66)

            for address, validator in validators.items():
                expected = validator["stake"] / total_stake * 100
                blocks = block_counts[address]
                actual = blocks / BLOCKS_COUNT * 100

                print(
                    f"{validator['name']:<15}"
                    f"{validator['stake']:<12}"
                    f"{expected:<15.2f}"
                    f"{blocks:<12}"
                    f"{actual:<12.2f}"
                )


if __name__ == "__main__":
    run_experiment()