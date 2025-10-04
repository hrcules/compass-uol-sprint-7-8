import logging
import os
import sys
import time

from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

load_dotenv()
sys.path.append("src")

from aws.config_s3 import S3Client
from aws.cloudwatch import setup_cloudwatch, log_to_cloudwatch
from rag.llm_rag_config import RAGSystem

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


async def listar_arquivos(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.info(
        f"Comando /listar de {update.effective_user.username} ({update.effective_user.id})"
    )
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.TYPING
    )

    try:
        s3_client = S3Client()
        objects = s3_client.list_objects()

        if objects:
            message = f"Arquivos no bucket ({len(objects)}): \n\n"
            for obj in objects[:10]:
                message += f"• {obj['Key']}\n"
            if len(objects) > 10:
                message += f"\n... e mais {len(objects) - 10} arquivos"
        else:
            message = "Bucket vazio"

        await update.message.reply_text(message)

    except Exception as e:
        logger.error(f"Erro ao listar S3: {e}")
        await update.message.reply_text(
            "Erro ao acessar S3, verifique suas credenciais."
        )


async def status_s3(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.info(
        f"Comando /status de {update.effective_user.username} ({update.effective_user.id})"
    )
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.TYPING
    )

    try:
        s3_client = S3Client()
        objects = s3_client.list_objects()
        bucket_name = s3_client.bucket_name

        message = f"**Status S3**\n\n"
        message += f"Bucket: `{bucket_name}`\n"
        message += f"Arquivos: {len(objects)}\n"
        message += f"Conexão: OK"

        await update.message.reply_text(message, parse_mode="Markdown")

    except Exception as e:
        logger.error(f"Erro no status S3: {e}")
        message = f"**Status S3**\n\n"
        message += f"Conexão: ERRO\n"
        message += f"Verifique credenciais AWS"
        await update.message.reply_text(message, parse_mode="Markdown")


async def ajuda(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.info(
        f"Comando /ajuda de {update.effective_user.username} ({update.effective_user.id})"
    )
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.TYPING
    )

    message = "**Comandos disponíveis:**\n\n"
    message += "`/listar` - Ver arquivos no S3\n"
    message += "`/status` - Status da conexão S3\n"

    await update.message.reply_text(message, parse_mode="Markdown")


# RAG
rag_system = None
active_conversations = {}
last_greeting_time = {}


async def handle_message(update, context):
    logger.info(
        f"Recebida mensagem: '{update.message.text}' de {update.effective_user.username} ({update.effective_user.id})"
    )
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.TYPING
    )

    message = update.message.text.lower()

    user_id = update.effective_user.id

    greeting_words = ["oi", "olá", "ola", "hey"]
    greeting_phrases = ["bom dia", "boa tarde", "boa noite"]

    message_words = message.split()
    is_greeting = any(word in message_words for word in greeting_words) or any(
        phrase in message for phrase in greeting_phrases
    )

    if active_conversations.get(user_id, False) and not is_greeting:
        logger.info(
            f"User {user_id} - Processando pergunta direta: {update.message.text}"
        )
        await process_direct_question(update, context, update.message.text)
        return

    if is_greeting:

        current_time = time.time()
        if (
            user_id in last_greeting_time
            and (current_time - last_greeting_time[user_id]) < 5
        ):
            return

        response = "Olá! Sou um bot de **Assistência Jurídica**! 🤖⚖️\n\n"
        response += "Posso te ajudar com dúvidas a respeito de perguntas relacionadas aos arquivos contidos em meu dataset.\n\n"
        response += 'Caso queira algumas sugestões do que perguntar, verifique o arquivo readme na sessão de "sugestões de busca" desse projeto.\n\n'
        response += "Vamos começar? Pode perguntar!"

        active_conversations[user_id] = True
        last_greeting_time[user_id] = current_time

        await update.message.reply_text(response, parse_mode="Markdown")

        global rag_system
        if rag_system is None:
            try:
                await update.message.reply_text("Preparando sistema de consultas...")
                s3_client = S3Client()
                rag_system = RAGSystem()
                rag_system.setup_from_s3(s3_client)
                await update.message.reply_text(
                    "Sistema pronto! Agora pode fazer suas perguntas."
                )
            except Exception as e:
                logger.error(f"Erro ao inicializar RAG: {e}")
                await update.message.reply_text(
                    "Houve um problema na inicialização. Tente novamente."
                )

    elif any(word in message for word in ["ajuda", "help", "comandos", "como usar"]):
        await update.message.reply_text(
            "Use `/ajuda` para ver todos os comandos disponíveis!",
            parse_mode="Markdown",
        )

    elif any(word in message for word in ["obrigado", "obrigada", "valeu", "thanks"]):
        await update.message.reply_text(
            "De nada! Estou aqui para ajudar com suas dúvidas jurídicas. 😊"
        )

    else:
        await update.message.reply_text(
            "Diga **olá** para iniciar uma conversa ou use `/ajuda` para ver comandos!",
            parse_mode="Markdown",
        )


async def process_direct_question(
    update: Update, context: ContextTypes.DEFAULT_TYPE, query: str
) -> None:
    """Processa perguntas diretas do usuário sem comando."""
    await process_rag_query(update, context, query)


async def process_rag_query(
    update: Update, context: ContextTypes.DEFAULT_TYPE, query: str
) -> None:
    """Função unificada para processar consultas RAG."""
    user_id = update.effective_user.id

    logger.info(
        f"Consulta RAG de {update.effective_user.username} ({user_id}): '{query}'"
    )
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.TYPING
    )

    global rag_system
    try:
        if rag_system is None:
            await update.message.reply_text("Inicializando sistema RAG...")
            s3_client = S3Client()
            rag_system = RAGSystem()
            rag_system.setup_from_s3(s3_client)
            await update.message.reply_text("Sistema pronto! Consultando...")

        response = rag_system.generate_answer(query)

        log_to_cloudwatch(f"Consulta: {query}")
        await update.message.reply_text(response, parse_mode="Markdown")

    except Exception as e:
        logger.error(f"Erro na consulta RAG: {e}")
        log_to_cloudwatch(f"Erro: {e}")
        await update.message.reply_text(f"Erro ao processar consulta: {e}")


def main():
    logger.info("Iniciando o bot...")
    setup_cloudwatch()
    log_to_cloudwatch("Bot iniciado")
    application = ApplicationBuilder().token(os.getenv("BOT_TOKEN")).build()

    application.add_handler(CommandHandler("listar", listar_arquivos))
    application.add_handler(CommandHandler("status", status_s3))
    application.add_handler(CommandHandler("ajuda", ajuda))

    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    application.run_polling()


if __name__ == "__main__":
    main()
