from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = "8592222629:AAGccd5NiMIguWKDSJHulAUD1Zg-v-SpMUA"
ADMIN_CHAT_ID = 2075645363  # your Telegram user ID

# ---------- DATA ----------
PRODUCTS = {

    "snowboards": [
        "Burton Custom – $520",
        "Ride Twinpig – $499",
        "GNU Riders Choice – $610",
        "Burton Process – $530",
        "Defenders of Awsome – $640",
        "Mountain Twin – $525",
        "Ride Warpig – $670",
        "Salomon Assassin – $550",

    ],

    "skis": [
        "Atomic Bent 90 – $480",
        "Salomon E stance – $520",
        "Arctic Glide 102 – $749",
        "Salomon Summit Raptor X – $899",
        "Atomic Frostline Elite 88 – $679",

    ],

    "sale": [
        "Burton Custom – $520",
        "Atomic Frostline Elite 88 – $679",

    ],

    "arrivals": [
        "GNU Riders Choice – $610",
        "Atomic Bent 90 – $480",
        "Burton Process – $530",
        "Arctic Glide 102 – $749",

    ],
}


# ---------- COMMANDS ----------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎿 Skis", callback_data="skis")],
        [InlineKeyboardButton("🏂 Snowboards", callback_data="snowboards")],
        [InlineKeyboardButton("💸 Sale", callback_data="sale")],
        [InlineKeyboardButton("🆕 Arrivals", callback_data="arrivals")],
        [InlineKeyboardButton("📏 Size Guide", callback_data="size")],
        [InlineKeyboardButton("🛒 Store", url="http://127.0.0.1:5000")]
    ]

    await update.message.reply_text(
        "*Welcome to Snow Shop!*\n\n"
        "We’ve got gear for the slopes 🏔️\n"
        "Choose an option below:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown",
    )


# ---------- BUTTON HANDLER ----------
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data in PRODUCTS:
        text = "*Available products:*\n\n" + "\n".join(PRODUCTS[data])
        await query.message.reply_text(text, parse_mode="Markdown")

    elif data == "size":
        await query.message.reply_text(
            "*📏 Size Guide*\n\n"
            "🧥 Jackets:\n"
            "S: 160–170cm\n"
            "M: 170–180cm\n"
            "L: 180–190cm\n\n"
            "🥾 Boots: True to size\n"
            "⛑ Helmets: Measure head circumference",
            parse_mode="Markdown",
        )

    elif data == "contact":
        await query.message.reply_text(
            "*📍 Contact & Location*\n\n"
            "🏔 Alpine Snow Shop\n"
            "⏰ 09:00 – 19:00\n"
            "📞 +1 555 123 456\n"
            "📸 Instagram: @alpinesnowshop",
            parse_mode="Markdown",
        )

    elif data == "staff":
        context.user_data["talking_to_staff"] = True
        await query.message.reply_text(
            "💬 *Send your message and our staff will reply shortly.*",
            parse_mode="Markdown",
        )


# ---------- STAFF MESSAGE FORWARD ----------
async def forward_to_staff(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if context.user_data.get("talking_to_staff"):
        await context.bot.send_message(
            chat_id=ADMIN_CHAT_ID,
            text=f"📩 Message from customer:\n\n{update.message.text}",
        )
        await update.message.reply_text("✅ Message sent to staff!")
        context.user_data["talking_to_staff"] = False


# ---------- MAIN ----------
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, forward_to_staff))

    print("❄️ Snow shop bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
