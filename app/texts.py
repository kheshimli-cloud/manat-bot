"""Botun göndərdiyi mesajların mətnləri."""
from datetime import date

from app.cbar import Rate, percent_change


def arrow(change: float) -> str:
    if change > 0.005:
        return "🔺"
    if change < -0.005:
        return "🔻"
    return "▫️"


def rates_message(day: date, rates: dict[str, Rate], prev: dict[str, Rate] | None,
                  codes: list[str]) -> str:
    """Əsas valyutaların siyahısı, dünənə görə dəyişikliklə birlikdə."""
    lines = [f"💱 <b>Mərkəzi Bankın məzənnələri</b> ({day.strftime('%d.%m.%Y')})", ""]
    for code in codes:
        rate = rates.get(code)
        if rate is None:
            continue
        line = f"{rate.nominal} {code} = <b>{rate.value:.4f}</b> AZN"
        if prev and code in prev:
            change = percent_change(prev[code].per_unit, rate.per_unit)
            line += f"  {arrow(change)} {change:+.2f}%"
        lines.append(line)
    lines += ["", "Çevirmək üçün: <code>/convert 100 USD</code>"]
    return "\n".join(lines)


def alerts(rates: dict[str, Rate], prev: dict[str, Rate] | None,
           codes: list[str], threshold: float) -> list[str]:
    """Dəyişikliyi həddən böyük olan valyutalar üçün xəbərdarlıq sətirləri."""
    if not prev:
        return []
    result = []
    for code in codes:
        if code in rates and code in prev:
            change = percent_change(prev[code].per_unit, rates[code].per_unit)
            if abs(change) >= threshold:
                result.append(f"⚠️ {code} {change:+.2f}% dəyişdi "
                              f"({prev[code].value:.4f} → {rates[code].value:.4f})")
    return result


HELP = (
    "🤖 <b>Manat Bot</b> — Mərkəzi Bankın rəsmi məzənnələri\n\n"
    "<b>Əmrlər:</b>\n"
    "/rates — bugünkü məzənnələr\n"
    "/convert 100 USD — 100 dolları manata çevir\n"
    "/convert 50 AZN EUR — 50 manatı avroya çevir\n"
    "/convert 100 USD EUR — dolları avroya çevir\n"
    "/change — dünənə görə dəyişikliklər\n"
    "/help — bu mesaj\n\n"
    "Hər səhər məzənnələr avtomatik göndərilir. "
    "Məzənnə kəskin dəyişəndə xəbərdarlıq gəlir."
)

CONVERT_USAGE = (
    "İstifadə qaydası:\n"
    "<code>/convert 100 USD</code> — dollardan manata\n"
    "<code>/convert 50 AZN EUR</code> — manatdan avroya\n"
    "<code>/convert 100 USD EUR</code> — dollardan avroya"
)

NO_DATA = "😕 Mərkəzi Bankın saytından məlumat almaq olmadı. Bir az sonra yenə yoxlayın."
