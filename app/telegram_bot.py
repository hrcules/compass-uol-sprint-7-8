import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from app.rag import carregar_base_vetorial
from app.config import TELEGRAM_TOKEN
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain_aws import ChatBedrockConverse

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Carregar base vetorial
db = carregar_base_vetorial("./chroma_db")
retriever = db.as_retriever()

# Inicializar modelo Bedrock
chat_llm = ChatBedrockConverse(
    credentials_profile_name="default",
    model="us.amazon.titan-text-express-v1",
    temperature=0.1,
    max_tokens=500
)

# Prompt base
prompt_template = """
Você é um assistente jurídico. Responda em português com base nos documentos fornecidos.

Pergunta: {question}
Resposta:
"""
PROMPT = PromptTemplate(template=prompt_template, input_variables=["question"])

qa_chain = RetrievalQA.from_chain_type(
    llm=chat_llm,
    retriever=retriever,
    chain_type="stuff",
    chain_type_kwargs={"prompt": PROMPT}
)

# Handlers do bot
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Olá! Sou seu chatbot jurídico. Pergunte algo sobre os documentos!")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = update.message.text
    response = qa_chain.run(user_input)
    await update.message.reply_text(response)

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot rodando no Telegram...")
    app.run_polling()

if __name__ == "__main__":
    main()