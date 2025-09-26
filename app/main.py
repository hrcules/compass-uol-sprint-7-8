import logging
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from fastapi import FastAPI, Request
import uvicorn
from .llm import responder_pergunta
from .config import TELEGRAM_TOKEN

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

app = FastAPI()

# Criamos a aplicação do Telegram, mas ainda não a inicializamos completamente
telegram_app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🤖 Olá! Sou seu assistente.")

async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pergunta = update.message.text
    await update.message.reply_text("🔎 Analisando documentos...")
    try:
        resposta = responder_pergunta(pergunta)
        await update.message.reply_text(resposta, parse_mode="Markdown")
    except Exception as e:
        await update.message.reply_text(f"⚠️ Erro ao processar: {str(e)}")

# Adicionamos os handlers
telegram_app.add_handler(CommandHandler("start", start))
telegram_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))


@app.on_event("startup")
async def on_startup():
    # Inicializa a aplicação do Telegram aqui
    print("Inicializando a aplicação do Telegram...")
    await telegram_app.initialize()
    await telegram_app.start()
    print("Aplicação do Telegram inicializada e pronta para receber webhooks.")


@app.on_event("shutdown")
async def on_shutdown():
    # Desliga a aplicação do Telegram
    print("Desligando a aplicação do Telegram...")
    await telegram_app.stop()


@app.post("/")
async def telegram_webhook(request: Request):
    try:
        body = await request.json()
        update = Update.de_json(body, telegram_app.bot)
        await telegram_app.process_update(update)
        return {"status": "ok"}
    except Exception as e:
        logging.error(f"Erro ao processar o webhook do Telegram: {e}")
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)