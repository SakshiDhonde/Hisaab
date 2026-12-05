
from decimal import Decimal
from modules.splitting import (
    split_equal,
    split_exact,
    split_percent
)


def test_equal_split():
    result = split_equal(100, [1, 2, 3])

    assert sum(result.values()) == Decimal("100.00")


def test_exact_split():
    result = split_exact(
        100,
        {1: 40, 2: 60}
    )

    assert result[1] == Decimal("40.00")
    assert result[2] == Decimal("60.00")


def test_percent_split():
    result = split_percent(
        100,
        {1: 50, 2: 30, 3: 20}
    )

    assert sum(result.values()) == Decimal("100.00")
