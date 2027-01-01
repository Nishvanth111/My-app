import pytest
from intelligence.validation.units import convert_value, check_unit_consistency


def test_length_conversion():
    assert convert_value(1000, "mm", "m") == pytest.approx(1.0)


def test_reject_incompatible_dimensions():
    with pytest.raises(ValueError):
        convert_value(1, "m", "kg")


def test_unknown_unit_warning():
    assert "unrecognised" in check_unit_consistency([{"name": "x", "unit": "furlong"}])[0]
