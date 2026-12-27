import secrets


def select_validator(utxo_set):
    """
    Select a validator proportionally to their locked stake.
    Returns the selected validator's address.
    """

    validators = utxo_set.get_validators()

    if not validators:
        raise ValueError("No validators available")

    total_stake = sum(validators.values())

    if total_stake <= 0:
        raise ValueError("Total stake must be positive")

    selection = secrets.randbelow(total_stake)

    current_stake = 0

    for address, stake in validators.items():
        current_stake += stake

        if selection < current_stake:
            return address

    raise RuntimeError("Validator selection failed")
