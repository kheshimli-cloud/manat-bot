"""Ayarlar. Hamısı mühit dəyişənlərindən (.env faylından) oxunur.

Token və digər gizli məlumatlar koda yazılmır, ona görə də Git-ə düşmür.
"""
import os
from datetime import time
from zoneinfo import ZoneInfo


def _parse_ids(raw: str) -> set[int]:
    """'123, 456' kimi mətni {123, 456} çoxluğuna çevirir."""
    ids = set()
    for part in raw.split(","):
        part = part.strip()
        if part:
            ids.add(int(part))
    return ids


def _parse_time(raw: str, tz: ZoneInfo) -> time:
    """'09:00' mətnini saat obyektinə çevirir."""
    hour, minute = raw.strip().split(":")
    return time(hour=int(hour), minute=int(minute), tzinfo=tz)


BOT_TOKEN = os.environ.get("BOT_TOKEN", "")

# Botdan istifadə edə bilən Telegram istifadəçilərinin ID-ləri
ALLOWED_USER_IDS = _parse_ids(os.environ.get("ALLOWED_USER_IDS", ""))

TIMEZONE = ZoneInfo(os.environ.get("TZ", "Asia/Baku"))

# Hər gün səhər məzənnələrin göndərilmə saatı
DAILY_TIME = _parse_time(os.environ.get("DAILY_TIME", "09:00"), TIMEZONE)

# Məzənnə neçə faizdən çox dəyişəndə xəbərdarlıq edilsin
ALERT_THRESHOLD = float(os.environ.get("ALERT_THRESHOLD", "1.0"))

# Mesajda göstərilən əsas valyutalar
MAIN_CURRENCIES = ["USD", "EUR", "RUB", "TRY", "GBP", "GEL", "CNY"]
