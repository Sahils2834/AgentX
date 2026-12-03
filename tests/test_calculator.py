
import pytest

from backend.tools.calculator import safe_calculate


def test_addition():
    assert safe_calculate("10 + 20") == 30


def test_multiplication():
    assert safe_calculate("100 * 50") == 5000


def test_power():
    assert safe_calculate("2 ** 10") == 1024


def test_square_root():
    assert safe_calculate("sqrt(144)") == 12


def test_division_by_zero():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        safe_calculate("10 / 0")


def test_empty_expression():
    with pytest.raises(ValueError, match="cannot be empty"):
        safe_calculate("")
