# bot.py - Qyro Game BOT с ежедневным бонусом
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import database as db
import casino
import shop
import admin

# Поставь свой токен
TOKEN = "8497217240:AAG_Plo_Jz3d_S0CGS8rtz7iPQQchlPBz_g"

# ====================== Команды =========================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    db.add_user(update.message.from_user.id, update.message.from_user.username)
    await update.message.reply_text(
        "🔥 Добро пожаловать в Qyro Game BOT!\n"
        "Используй /help для списка команд"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "/balance — показать баланс\n"
        "/casino <usd/eur/gold> <ставка> — играть в казино\n"
        "/shop — магазин\n"
        "/buy <предмет> — купить предмет\n"
        "/items — показать предметы\n"
        "/leaderboard — топ игроков\n"
        "/addmoney <usd/eur/gold> <сумма> <user_id> — админ начисление\n"
        "/daily — получить ежедневный бонус $100"
    )

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    usd, eur, gold = db.get_balance(user_id)
    await update.message.reply_text(f"💵 {usd} $, 💶 {eur} €, 🪙 {gold} кг золота")

async def casino_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    try:
        currency = context.args[0].lower()
        bet = float(context.args[1])
    except:
        await update.message.reply_text("❌ Используй: /casino <usd/eur/gold> <ставка>")
        return
    success, msg = casino.play_casino(user_id, currency, bet)
    await update.message.reply_text(msg)

async def shop_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = "🏬 Магазин:\n"
    for item, info in shop.SHOP_ITEMS.items():
        msg += f"{item} — {info['price']} {info['currency'].upper()}\n"
    await update.message.reply_text(msg)

async def buy_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    try:
        item_name = context.args[0].lower()
    except:
        await update.message.reply_text("❌ Используй: /buy <предмет>")
        return
    success, msg = shop.buy_item(user_id, item_name)
    await update.message.reply_text(msg)

async def items_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    items = db.get_items(user_id)
    if not items:
        await update.message.reply_text("Нет предметов")
    else:
        msg = "🎁 Ваши предметы:\n"
        for i in items:
            msg += f"{i[0]} x{i[1]}\n"
        await update.message.reply_text(msg)

async def leaderboard_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    top = db.get_leaderboard()
    msg = "🏆 Топ игроков:\n"
    for i, (name, total) in enumerate(top, start=1):
        msg += f"{i}. {name} — {round(total,2)} условной валюты\n"
    await update.message.reply_text(msg)

async def addmoney_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = update.message.from_user.id
    try:
        currency = context.args[0].lower()
        amount = float(context.args[1])
        user_id = int(context.args[2])
    except:
        await update.message.reply_text("❌ Используй: /addmoney <usd/eur/gold> <сумма> <user_id>")
        return
    if admin.admin_add(user_id, currency, amount, admin_id):
        await update.message.reply_text("✅ Валюта начислена")
    else:
        await update.message.reply_text("❌ Не админ или ошибка")

# ====================== Ежедневный бонус =======================
async def daily_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    success, msg = db.give_daily_bonus(user_id)
    await update.message.reply_text(msg)

# ====================== Запуск бота ===========================
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()

    # Регистрация команд
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("balance", balance))
    app.add_handler(CommandHandler("casino", casino_cmd))
    app.add_handler(CommandHandler("shop", shop_cmd))
    app.add_handler(CommandHandler("buy", buy_cmd))
    app.add_handler(CommandHandler("items", items_cmd))
    app.add_handler(CommandHandler("leaderboard", leaderboard_cmd))
    app.add_handler(CommandHandler("addmoney", addmoney_cmd))
    app.add_handler(CommandHandler("daily", daily_cmd))  # Ежедневный бонус

    print("Qyro Game BOT запущен...")
    app.run_polling()
