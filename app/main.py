"""Manat Bot — Telegram botunun giriş nöqtəsi.

Bot "polling" rejimində işləyir: özü Telegram serverindən yeni mesajları soruşur.
Ona görə VM-də heç bir port açmaq lazım deyil.
"""
import html
import logging
from datetime import date, datetime, timedelta
from functools import wraps

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (Application, CallbackQueryHandler, CommandHandler,
                          ContextTypes)

from app import cbar, config, texts

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    level=logging.INFO,
)
# httpx hər sorğunu loglamasın, loglar səliqəli qalsın
logging.getLogger("httpx").setLevel(logging.WARNING)
log = logging.getLogger("manat-bot")


# ---------- Köməkçi funksiyalar ----------

def today() -> date:
    return datetime.now(config.TIMEZONE).date()


def menu() -> InlineKeyboardMarkup:
    """Mesajın altında görünən düymələr."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💱 Məzənnələr", callback_data="rates"),
         InlineKeyboardButton("📈 Dəyişiklik", callback_data="change")],
        [InlineKeyboardButton("🔄 100 USD → AZN", callback_data="conv_usd"),
         InlineKeyboardButton("🔄 100 EUR → AZN", callback_data="conv_eur")],
        [InlineKeyboardButton("❓ Kömək", callback_data="help")],
    ])


def only_allowed(handler):
    """Yalnız icazəli istifadəçilərə cavab verən dekorator.

    İcazəsi olmayana öz ID-sini göstəririk ki, admin onu .env-ə əlavə edə bilsin.
    """
    @wraps(handler)
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        user = update.effective_user
        if user is None or user.id not in config.ALLOWED_USER_IDS:
            log.warning("İcazəsiz giriş cəhdi: %s", user.id if user else "?")
            if update.effective_message:
                await update.effective_message.reply_text(
                    f"⛔ Bu botdan istifadə icazəniz yoxdur.\nSizin ID: {user.id if user else '?'}"
                )
            return
        return await handler(update, context)
    return wrapper


async def latest_with_previous():
    """Ən son məzənnələri və ondan əvvəlki günün məzənnələrini qaytarır."""
    latest = await cbar.fetch_latest(today())
    if latest is None:
        return None
    day, rates = latest
    previous = await cbar.fetch_latest(day - timedelta(days=1))
    prev_rates = previous[1] if previous else None
    return day, rates, prev_rates


async def build_rates_text() -> str:
    data = await latest_with_previous()
    if data is None:
        return texts.NO_DATA
    day, rates, prev = data
    return texts.rates_message(day, rates, prev, config.MAIN_CURRENCIES)


async def build_change_text() -> str:
    data = await latest_with_previous()
    if data is None:
        return texts.NO_DATA
    day, rates, prev = data
    found = texts.alerts(rates, prev, config.MAIN_CURRENCIES, config.ALERT_THRESHOLD)
    if found:
        return "📈 <b>Kəskin dəyişikliklər</b>\n\n" + "\n".join(found)
    return (f"✅ {day.strftime('%d.%m.%Y')}: heç bir əsas valyuta "
            f"{config.ALERT_THRESHOLD}%-dən çox dəyişməyib.")


async def build_convert_text(amount: float, from_code: str, to_code: str) -> str:
    latest = await cbar.fetch_latest(today())
    if latest is None:
        return texts.NO_DATA
    day, rates = latest
    try:
        result = cbar.convert(amount, from_code, to_code, rates)
    except KeyError as err:
        code = html.escape(str(err.args[0]))
        return f"❌ <b>{code}</b> valyutası tapılmadı. Nümunə: USD, EUR, RUB, TRY"
    return (f"🔄 <b>{amount:,.2f} {from_code}</b> = <b>{result:,.2f} {to_code}</b>\n"
            f"<i>Mərkəzi Bankın {day.strftime('%d.%m.%Y')} tarixli məzənnəsi ilə</i>")


# ---------- Əmrlər ----------

@only_allowed
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = html.escape(update.effective_user.first_name or "")
    await update.message.reply_html(
        f"Salam, {name}! 👋\n\n" + texts.HELP, reply_markup=menu()
    )


@only_allowed
async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_html(texts.HELP, reply_markup=menu())


@only_allowed
async def rates_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_html(await build_rates_text(), reply_markup=menu())


@only_allowed
async def change_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_html(await build_change_text(), reply_markup=menu())


@only_allowed
async def convert_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # context.args = ["100", "USD"] və ya ["100", "AZN", "EUR"]
    args = context.args
    if len(args) not in (2, 3):
        await update.message.reply_html(texts.CONVERT_USAGE)
        return
    try:
        amount = float(args[0].replace(",", "."))
    except ValueError:
        await update.message.reply_html("❌ Məbləğ rəqəm olmalıdır.\n\n" + texts.CONVERT_USAGE)
        return
    if amount <= 0 or amount > 1_000_000_000:
        await update.message.reply_html("❌ Məbləğ 0-dan böyük olmalıdır.")
        return
    from_code = args[1].upper()
    to_code = args[2].upper() if len(args) == 3 else "AZN"
    await update.message.reply_html(await build_convert_text(amount, from_code, to_code))


@only_allowed
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Düyməli menyuya basılanda işləyir."""
    query = update.callback_query
    await query.answer()  # düymədəki "yüklənir" işarəsini söndürür
    if query.data == "rates":
        text = await build_rates_text()
    elif query.data == "change":
        text = await build_change_text()
    elif query.data == "conv_usd":
        text = await build_convert_text(100, "USD", "AZN")
    elif query.data == "conv_eur":
        text = await build_convert_text(100, "EUR", "AZN")
    else:
        text = texts.HELP
    await query.message.reply_html(text, reply_markup=menu())


# ---------- Cədvəllə işləyən tapşırıq ----------

async def daily_job(context: ContextTypes.DEFAULT_TYPE):
    """Hər səhər bütün icazəli istifadəçilərə məzənnələri göndərir."""
    data = await latest_with_previous()
    if data is None:
        log.error("Səhər mesajı: CBAR-dan məlumat alınmadı")
        return
    day, rates, prev = data
    text = "☀️ Sabahınız xeyir!\n\n" + texts.rates_message(day, rates, prev, config.MAIN_CURRENCIES)
    found = texts.alerts(rates, prev, config.MAIN_CURRENCIES, config.ALERT_THRESHOLD)
    if found:
        text += "\n\n<b>Diqqət!</b>\n" + "\n".join(found)

    for user_id in config.ALLOWED_USER_IDS:
        try:
            await context.bot.send_message(user_id, text, parse_mode="HTML")
        except Exception as err:  # bir istifadəçiyə göndərilməsə, digərləri yenə alsın
            log.warning("%s istifadəçisinə göndərilmədi: %s", user_id, err)
    log.info("Səhər mesajı %d istifadəçiyə göndərildi", len(config.ALLOWED_USER_IDS))


# ---------- Xətalar ----------

async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE):
    """İstənilən gözlənilməz xəta burada tutulur, bot dayanmır."""
    log.exception("Xəta baş verdi", exc_info=context.error)
    if isinstance(update, Update) and update.effective_message:
        try:
            await update.effective_message.reply_text("⚠️ Xəta baş verdi, bir az sonra yenə yoxlayın.")
        except Exception:
            pass


def main():
    if not config.BOT_TOKEN:
        raise SystemExit("BOT_TOKEN təyin olunmayıb. .env faylını yoxlayın.")
    if not config.ALLOWED_USER_IDS:
        log.warning("ALLOWED_USER_IDS boşdur — bot heç kimə cavab verməyəcək!")

    app = Application.builder().token(config.BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("rates", rates_cmd))
    app.add_handler(CommandHandler("convert", convert_cmd))
    app.add_handler(CommandHandler("change", change_cmd))
    app.add_handler(CallbackQueryHandler(button))
    app.add_error_handler(on_error)

    app.job_queue.run_daily(daily_job, time=config.DAILY_TIME, name="daily_rates")

    log.info("Bot işə düşdü. Səhər mesajı saat %s-da göndəriləcək.",
             config.DAILY_TIME.strftime("%H:%M"))
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
