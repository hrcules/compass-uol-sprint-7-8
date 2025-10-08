

import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from config import TELEGRAM_BOT_TOKEN

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Responde ao /start"""
    await update.message.reply_text("✅ Bot funcionando! Token OK!")

async def echo_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ecoa qualquer mensagem recebida"""
    text = update.message.text
    await update.message.reply_text(f"Você disse: {text}")

def main():
    print("🤖 Testando bot do Telegram...")
    print(f"Token: {TELEGRAM_BOT_TOKEN[:20]}...")

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo_message))

    print("✅ Bot iniciado! Envie /start no Telegram")
    print("   Pressione Ctrl+C para parar\n")

    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
