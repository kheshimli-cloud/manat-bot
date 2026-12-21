"""Mərkəzi Bankın (CBAR) rəsmi məzənnələrini oxuyan modul.

CBAR hər gün məzənnələri açıq XML faylı kimi dərc edir:
    https://www.cbar.az/currencies/21.12.2026.xml
API açarı və qeydiyyat lazım deyil.
"""
import logging
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import date, timedelta

import httpx

log = logging.getLogger(__name__)

CBAR_URL = "https://www.cbar.az/currencies/{day}.xml"

# Bank metalları (qızıl, gümüş və s.) valyuta deyil, onları çeviricidə göstərmirik
METALS = {"XAU", "XAG", "XPT", "XPD"}


@dataclass
class Rate:
    code: str        # USD
    name: str        # 1 ABŞ dolları
    nominal: int     # 1 (yapon yeni üçün 100)
    value: float     # nominal qədər valyutanın manatla qiyməti

    @property
    def per_unit(self) -> float:
        """1 vahid valyutanın manatla qiyməti."""
        return self.value / self.nominal


def parse_xml(text: str) -> dict[str, Rate]:
    """CBAR-ın XML mətnini {kod: Rate} lüğətinə çevirir."""
    root = ET.fromstring(text)
    rates: dict[str, Rate] = {}
    for valute in root.iter("Valute"):
        code = valute.get("Code", "").upper()
        if not code or code in METALS:
            continue
        nominal_text = valute.findtext("Nominal", "1")
        # Nominal bəzən "100" kimi, bəzən "1 t.u." kimi olur, yalnız rəqəmi götürürük
        match = re.search(r"\d+", nominal_text)
        nominal = int(match.group()) if match else 1
        value = float(valute.findtext("Value", "0").replace(",", "."))
        name = (valute.findtext("Name") or code).strip()
        rates[code] = Rate(code=code, name=name, nominal=nominal, value=value)
    return rates


# Yaddaşda saxlanılan məzənnələr: eyni günü təkrar-təkrar yükləməyək
_cache: dict[date, dict[str, Rate]] = {}


async def fetch_rates(day: date) -> dict[str, Rate] | None:
    """Verilmiş günün məzənnələrini gətirir. Tapılmasa None qaytarır."""
    if day in _cache:
        return _cache[day]

    url = CBAR_URL.format(day=day.strftime("%d.%m.%Y"))
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(url)
        if resp.status_code != 200:
            return None
        rates = parse_xml(resp.text)
    except (httpx.HTTPError, ET.ParseError, ValueError) as err:
        # Şəbəkə və ya format xətası botu dayandırmamalıdır
        log.warning("CBAR %s üçün oxunmadı: %s", day, err)
        return None

    if not rates:
        return None
    _cache[day] = rates
    return rates


async def fetch_latest(start: date, max_days_back: int = 7) -> tuple[date, dict[str, Rate]] | None:
    """start günündən geriyə doğru ilk mövcud məzənnəni tapır.

    Məsələn, səhər tezdən bu günün faylı hələ dərc olunmayıbsa, dünənkini götürür.
    """
    for i in range(max_days_back + 1):
        day = start - timedelta(days=i)
        rates = await fetch_rates(day)
        if rates:
            return day, rates
    return None


def convert(amount: float, from_code: str, to_code: str, rates: dict[str, Rate]) -> float:
    """Məbləği bir valyutadan digərinə çevirir. Manat (AZN) əsas valyutadır."""

    def azn_value(code: str) -> float:
        if code == "AZN":
            return 1.0
        if code not in rates:
            raise KeyError(code)
        return rates[code].per_unit

    return amount * azn_value(from_code) / azn_value(to_code)


def percent_change(old: float, new: float) -> float:
    """İki qiymət arasındakı faiz dəyişikliyi."""
    if old == 0:
        return 0.0
    return (new - old) / old * 100
