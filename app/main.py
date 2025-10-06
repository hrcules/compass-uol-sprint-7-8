import logging
import os
import json
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
from fastapi import FastAPI, Request
import uvicorn
from .llm import responder_pergunta
from .config import TELEGRAM_TOKEN, AWS_REGION
from .cloudwatch import CloudWatchLogger

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

LOG_GROUP = os.getenv('CLOUDWATCH_LOG_GROUP', 'Chatbot-Default-Logs')

logger_cw = CloudWatchLogger(
    log_group_name=LOG_GROUP,
    log_stream_name_prefix='interacoes',
    region_name=AWS_REGION
)

app = FastAPI()
telegram_app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger_cw.log(f"✅ Comando /start recebido do chat_id: {update.message.chat_id}")
    await update.message.reply_text("🤖 Olá! Sou seu assistente.")

async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    pergunta = update.message.text
    
    logger_cw.log(f"🙋 Pergunta recebida do chat_id={chat_id}: '{pergunta}'")
    await update.message.reply_text("🔎 Analisando documentos...")

    try:
        resposta = responder_pergunta(pergunta)
        logger_cw.log(f"🤖 Resposta gerada para chat_id={chat_id}: '{resposta}'")
        await update.message.reply_text(resposta)
    except Exception as e:
        error_message = f"❌ ERRO ao processar no chat_id={chat_id}: {str(e)}"
        logger_cw.log(error_message)
        await update.message.reply_text(f"⚠️ Ocorreu um erro interno ao processar sua pergunta.")

telegram_app.add_handler(CommandHandler("start", start))
telegram_app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))

@app.on_event("startup")
async def on_startup():
    print("Inicializando a aplicação do Telegram...")
    await telegram_app.initialize()
    await telegram_app.start()
    print("Aplicação do Telegram inicializada e pronta para receber webhooks.")

@app.on_event("shutdown")
async def on_shutdown():
    print("Desligando a aplicação do Telegram...")
    await telegram_app.stop()

@app.post("/webhook")
async def telegram_webhook(request: Request):
    try:
        body = await request.json()
        logger_cw.log(f"📥 Webhook recebido: {json.dumps(body)}")
        update = Update.de_json(body, telegram_app.bot)
        await telegram_app.process_update(update)
        return {"status": "ok"}
    except Exception as e:
        error_message = f"❌ Erro CRÍTICO ao processar webhook: {e}"
        logging.error(error_message)
        logger_cw.log(error_message)
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)