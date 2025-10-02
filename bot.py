import os
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# گرفتن اطلاعات از Environment در Render
BOT_TOKEN = os.getenv("BOT_TOKEN")
API_URL = os.getenv("API_URL")  # مثلا: https://mysite.com/wp-json/tgmanager/v1
API_TOKEN = os.getenv("API_TOKEN")

HEADERS = {"Authorization": f"Bearer {API_TOKEN}"}

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("سلام 👋\nدستور /products رو بزن تا لیست محصولات رو ببینی.")

# لیست محصولات
async def products(update: Update, context: ContextTypes.DEFAULT_TYPE):
    r = requests.get(f"{API_URL}/products", headers=HEADERS)
    data = r.json()

    keyboard = []
    for p in data:
        keyboard.append([InlineKeyboardButton(f"{p['name']} - {p['price']}", callback_data=f"product_{p['id']}")])

    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("📦 محصولات:", reply_markup=reply_markup)

# جزئیات محصول
async def product_detail(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    product_id = query.data.split("_")[1]

    r = requests.get(f"{API_URL}/products", headers=HEADERS)
    data = r.json()
    product = next((p for p in data if str(p['id']) == str(product_id)), None)

    if product:
        text = f"""
📦 {product['name']}
💰 قیمت: {product['price']}
🎉 تخفیف: {product['sale_price']}
📦 موجودی: {product['stock']}
📝 توضیحات: {product['description'][:100]}...
"""
        await query.edit_message_text(text)
    else:
        await query.edit_message_text("❌ محصول پیدا نشد.")

# اجرای ربات
def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("products", products))
    app.add_handler(CallbackQueryHandler(product_detail, pattern="^product_"))
    app.run_polling()

if __name__ == "__main__":
    main()
