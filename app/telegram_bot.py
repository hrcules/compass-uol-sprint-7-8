import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
from langchain.chains import RetrievalQA
from langchain_aws import BedrockLLM
from app.rag import get_vectorstore
from app.config import TELEGRAM_TOKEN, BEDROCK_LLM_MODEL, AWS_REGION

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Inicializa RAG
vectordb = get_vectorstore()
llm = BedrockLLM(model_id=BEDROCK_LLM_MODEL, region_name=AWS_REGION)
qa_chain = RetrievalQA.from_chain_type(llm=llm, retriever=vectordb.as_retriever())


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Olá! Sou o Chatbot Jurídico 🤖. Pergunte algo sobre os documentos!")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_msg = update.message.text
    logger.info(f"Pergunta recebida: {user_msg}")

    response = qa_chain.run(user_msg)
    await update.message.reply_text(response)


def main():
    application = Application.builder().token(TELEGRAM_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("🚀 Bot do Telegram iniciado!")
    application.run_polling()


if __name__ == "__main__":
    main()