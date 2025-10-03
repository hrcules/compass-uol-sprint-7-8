import logging
import os
from dotenv import load_dotenv

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

import chatbot_rag as rag

load_dotenv()

# logging pra ajudar a depurar
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


# Este dicionário irá armazenar uma instância da cadeia de conversação para cada usuário.
# A chave será o ID do chat e o valor será o objeto 'chain'.
user_chains = {}

# Carregamento do vector store e do llm quando o bot inicia.
VECTOR_STORE, LLM = rag.load_reusable_components()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    # Quando é dado o /start envia a mensagem de boas vindas
    await update.message.reply_text(
        "Olá! Eu sou o Juridinho, seu assistente jurídico. 🤓\n"
        "Envie sua pergunta sobre o documento e eu farei o meu melhor para responder."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    #Processamento da mensagem do usuário, e resposta da rag
    chat_id = update.effective_chat.id
    user_message = update.message.text
    
    logger.info(f"Mensagem recebida do chat ID {chat_id}: {user_message}")

    #Verifica se o usuário já tem uma cadeia de conversas com o modelo
    if chat_id not in user_chains:
        logger.info(f"Criando uma nova cadeia de conversação para o chat ID {chat_id}.")
        # Se não existir, cria uma nova usando nossos componentes reutilizáveis
        user_chains[chat_id] = rag.create_conversational_chain(VECTOR_STORE, LLM)
        logger.info(f"Cadeia criada para o chat ID {chat_id}")
    #Pega a cadeia de conversas do usuário
    chain = user_chains[chat_id]
    
    #Envia uma mensagem de "digitando..." para o usuário saber que o modelo está processando
    await context.bot.send_chat_action(chat_id=chat_id, action='typing')

    #Obtém a resposta do backend
    try:
        response = rag.get_rag_response(chain, user_message)
        logger.info(f"Resposta enviada ao chat ID {chat_id}")
        await update.message.reply_text(response)
    except Exception as e:
        logger.error(f"Erro ao processar mensagem para o chat ID {chat_id}: {e}")
        await update.message.reply_text("Desculpe, ocorreu um erro ao processar sua solicitação. Tente novamente.")


def main() -> None:
    #Inicia o bot
    telegram_token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not telegram_token:
        logger.error("Token do Telegram não encontrado nas variáveis de ambiente.")
        raise ValueError("Erro no token do bot")

    #Cria a aplicação do bot
    logger.info("Inicializando aplicação do Telegram...")
    application = Application.builder().token(telegram_token).build()

    #Handlers para os comandos e mensagens
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    #Escuta por mensagens novas
    logger.info("Bot iniciado e aguardando mensagens.")
    application.run_polling()


if __name__ == '__main__':
    main()