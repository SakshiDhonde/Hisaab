
from decimal import Decimal, ROUND_HALF_UP


def to_paisa(amount):
    return Decimal(str(amount)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


def split_equal(total_amount, member_ids):
    total = to_paisa(total_amount)

    if not member_ids:
        raise ValueError("Members list cannot be empty")

    total_paisa = int(total * 100)
    count = len(member_ids)

    base = total_paisa // count
    remainder = total_paisa % count

    shares = {}

    for index, member_id in enumerate(member_ids):
        amount = base + (1 if index < remainder else 0)
        shares[member_id] = Decimal(amount) / 100

    return shares


def split_exact(total_amount, shares):
    total = to_paisa(total_amount)

    converted = {
        member_id: to_paisa(amount)
        for member_id, amount in shares.items()
    }

    if sum(converted.values(), Decimal("0.00")) != total:
        raise ValueError("Exact shares must equal total amount")

    if any(amount < 0 for amount in converted.values()):
        raise ValueError("Share cannot be negative")

    return converted


def split_percent(total_amount, percentages):
    total = to_paisa(total_amount)

    converted = {
        member_id: Decimal(str(percent))
        for member_id, percent in percentages.items()
    }

    if not converted:
        raise ValueError("Percentages cannot be empty")

    if any(percent < 0 for percent in converted.values()):
        raise ValueError("Percentage cannot be negative")

    if sum(converted.values()) != Decimal("100"):
        raise ValueError("Percentages must total 100")

    member_ids = list(converted.keys())
    total_paisa = int(total * 100)

    shares = {}
    allocated = 0

    for member_id in member_ids[:-1]:
        amount = int(
            (Decimal(total_paisa) * converted[member_id] / 100)
            .quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        )

        shares[member_id] = Decimal(amount) / 100
        allocated += amount

    last_member = member_ids[-1]
    shares[last_member] = Decimal(total_paisa - allocated) / 100

    return shares
