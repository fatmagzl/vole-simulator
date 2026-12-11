
import pytest
from float8 import add_float8

def test_add_same_number():
    assert add_float8("00111100", "00111100") == "01001100"

def test_zero_plus_number():
    assert add_float8("00000000", "00111100") == "00111100"

def test_number_plus_zero():
    assert add_float8("00111100", "00000000") == "00111100"

def test_positive_plus_negative():
    assert add_float8("00111100", "10110100") == "00111000"

def test_opposite_numbers():
    assert add_float8("00111100", "10111100") == "00000000"

def test_float_overflow():
    with pytest.raises(OverflowError):
        add_float8("01111100", "01111100")

def test_positive_numbers_different_exponents():
    assert add_float8("01001000", "00111000") == "01001100"

def test_negative_numbers_different_exponents():
    assert add_float8("11001000", "10111000") == "11001100"

def test_different_exponents_opposite_signs():
    assert add_float8("01001000", "10111000") == "00111000"

def test_opposite_numbers_cancel():
    assert add_float8("00001000", "10001000") == "00000000"

def test_float_underflow():
    assert add_float8("00001001", "10001000") == "00000000"

def test_mantissa_truncation():
    assert add_float8("01001001", "00111001") == "01001101"