import os
import requests
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import asyncio
import threading

# --- تنظیمات اولیه ---
TELEGRAM_TOKEN = "8891903965:AAFY-81_8XrRzVj1Ia-t5g1Cpb4MqtD3TnM"  # توکن ربات خود را اینجا قرار دهید
CONFIG_URL = "https://raw.githubusercontent.com/Code-Leafy/G2rayXCodeLeafy/main/configs.txt"

# --- راه‌اندازی فلاسک برای نگهداری Render ---
app = Flask(__name__)

@app.route('/')
def home():
    return "ربات من زنده است!"

@app.route('/health')
def health():
    return "OK"

# --- منطق اصلی ربات تلگرام ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("سلام! 👋\n\nبرای دریافت آخرین فایل کانفیگ‌ها، دستور /get_config را بفرستید.")

async def get_config(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    await update.message.reply_text("در حال دریافت فایل از گیت‌هاب ...")
    try:
        response = requests.get(CONFIG_URL)
        response.raise_for_status()
        file_content = response.text
        
        with open("configs.txt", "w", encoding="utf-8") as f:
            f.write(file_content)
        
        with open("configs.txt", "rb") as f:
            await update.message.reply_document(
                document=f,
                filename="configs.txt",
                caption="فایل کانفیگ‌های G2ray که درخواست کرده بودید.\nلطفاً کانفیگ‌ها را به صورت دستی تست کنید."
            )
        await update.message.reply_text("✅ فایل ارسال شد.")
    except Exception as e:
        await update.message.reply_text(f"❌ خطا: {e}")

# --- تابعی برای اجرای ربات در یک ترد جداگانه ---
def run_bot():
    bot_app = Application.builder().token(TELEGRAM_TOKEN).build()
    bot_app.add_handler(CommandHandler("start", start))
    bot_app.add_handler(CommandHandler("get_config", get_config))
    print("ربات در حال اجرا است...")
    bot_app.run_polling()

# --- نقطه شروع برنامه ---
if __name__ == "__main__":
    # اجرای ربات در یک ترد (رشته) جداگانه
    bot_thread = threading.Thread(target=run_bot)
    bot_thread.start()
    
    # اجرای سرور Flask برای نگهداری سرویس Render
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)