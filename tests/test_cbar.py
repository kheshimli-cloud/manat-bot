"""Avtomatik testlər. CI hər push-da bunları işə salır.

Lokal işə salmaq: pytest
"""
from datetime import date
from pathlib import Path

import pytest

from app import cbar, texts

SAMPLE = (Path(__file__).parent / "sample.xml").read_text(encoding="utf-8")


def test_parse_skips_metals():
    rates = cbar.parse_xml(SAMPLE)
    assert "XAU" not in rates
    assert set(rates) == {"USD", "EUR", "JPY"}


def test_parse_values_and_nominal():
    rates = cbar.parse_xml(SAMPLE)
    assert rates["USD"].value == 1.7
    assert rates["JPY"].nominal == 100
    assert rates["JPY"].per_unit == pytest.approx(0.011)


def test_convert_to_azn():
    rates = cbar.parse_xml(SAMPLE)
    assert cbar.convert(100, "USD", "AZN", rates) == pytest.approx(170)


def test_convert_from_azn():
    rates = cbar.parse_xml(SAMPLE)
    assert cbar.convert(170, "AZN", "USD", rates) == pytest.approx(100)


def test_convert_cross():
    rates = cbar.parse_xml(SAMPLE)
    # 185 USD * 1.70 = 314.5 AZN = 170 EUR
    assert cbar.convert(185, "USD", "EUR", rates) == pytest.approx(170)


def test_convert_unknown_currency():
    rates = cbar.parse_xml(SAMPLE)
    with pytest.raises(KeyError):
        cbar.convert(1, "XYZ", "AZN", rates)


def test_percent_change():
    assert cbar.percent_change(100, 102) == pytest.approx(2)
    assert cbar.percent_change(0, 5) == 0


def test_alerts_threshold():
    today = cbar.parse_xml(SAMPLE)
    yesterday = cbar.parse_xml(SAMPLE.replace("1.8500", "1.8000"))  # EUR 2.8% artıb
    found = texts.alerts(today, yesterday, ["USD", "EUR"], threshold=1.0)
    assert len(found) == 1
    assert "EUR" in found[0]


def test_rates_message_contains_currencies():
    rates = cbar.parse_xml(SAMPLE)
    msg = texts.rates_message(date(2026, 12, 19), rates, None, ["USD", "EUR", "GBP"])
    assert "USD" in msg and "EUR" in msg
    assert "GBP" not in msg  # nümunədə yoxdur, göstərilməməlidir
