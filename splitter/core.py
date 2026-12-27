"""Core logic for splitting shared expenses."""
from collections import defaultdict


def split_equal(total, people):
    share = round(total / len(people), 2)
    return {person: share for person in people}


def split_custom(total, splits):
    """Split total according to custom amounts.

    Args:
        total (float): total amount to split.
        splits (dict): mapping of person -> amount they should pay.

    Returns:
        dict: mapping of person -> amount they should pay.

    Raises:
        ValueError: if sum of splits does not equal total (within 0.01 tolerance).
    """
    # Ensure amounts are rounded to 2 decimals
    rounded = {person: round(amount, 2) for person, amount in splits.items()}
    total_split = round(sum(rounded.values()), 2)
    if abs(total_split - round(total, 2)) > 0.01:
        raise ValueError(
            f"Sum of custom splits ({total_split}) does not match total ({total})"
        )
    return rounded


def balances(expenses):
    """expenses: list of dicts like {"paid_by": "Asha", "amount": 900, "split_between": ["Asha", "Ravi"]}"""
    balance = defaultdict(float)
    for expense in expenses:
        # Determine split method
        if "split_amounts" in expense:
            # custom split amounts provided as dict person->amount
            shares = split_custom(expense["amount"], expense["split_amounts"])
        else:
            shares = split_equal(expense["amount"], expense["split_between"])
        balance[expense["paid_by"]] += expense["amount"]
        for person, share in shares.items():
            balance[person] -= share
    return {person: round(amount, 2) for person, amount in balance.items()}


def settle_up(expenses):
    bal = balances(expenses)
    owes = sorted([(p, -a) for p, a in bal.items() if a < 0], key=lambda x: -x[1])
    gets = sorted([(p, a) for p, a in bal.items() if a > 0], key=lambda x: -x[1])

    payments = []
    i = j = 0
    while i < len(owes) and j < len(gets):
        debtor, debt = owes[i]
        creditor, credit = gets[j]
        amount = round(min(debt, credit), 2)
        payments.append((debtor, creditor, amount))
        owes[i] = (debtor, debt - amount)
        gets[j] = (creditor, credit - amount)
        if owes[i][1] < 0.01:
            i += 1
        if gets[j][1] < 0.01:
            j += 1
    return payments
