import logging
import os
import sys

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
from rag.config_rag import RAGSystem

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


async def inicio(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.info(
        f"Recebido comando /inicio de {update.effective_user.username} ({update.effective_user.id})"
    )
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.TYPING
    )
    message = "Bem-vindo ao Consultor Jurídico!\n\n"
    message += "**Comandos disponíveis:**\n\n"
    message += "`/inicio` - Iniciar bot\n"
    message += "`/listar` - Ver arquivos no S3\n"
    message += "`/status` - Status da conexão S3\n"
    message += "`/consultar` - Fazer consulta jurídica\n"
    message += "`/ajuda` - Comandos disponíveis"

    await update.message.reply_text(message, parse_mode="Markdown")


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
    message += "`/inicio` - Iniciar bot\n"
    message += "`/listar` - Ver arquivos no S3\n"
    message += "`/status` - Status da conexão S3\n"
    message += "`/consultar` - Fazer consulta jurídica\n"
    message += "`/ajuda` - Comandos disponíveis\n"

    await update.message.reply_text(message, parse_mode="Markdown")


# RAG
rag_system = None
user_contexts = {}


def get_current_context(user_id: int) -> str:
    if user_id not in user_contexts:
        return ""

    context = user_contexts[user_id]
    return context["topic"]


def update_context_from_response(user_id: int, query: str, response: str):
    sources = []
    if "Fontes Consultadas:" in response:
        sources_text = response.split("Fontes Consultadas:")[1].strip()
        sources = [s.strip() for s in sources_text.split(",")]

    topic = response.split(".")[0][:100] if response else query

    user_contexts[user_id] = {
        "topic": topic,
        "document": sources[0] if sources else "documento não identificado",
        "last_query": query,
        "last_response": response.split("\n\nFontes")[0],
    }


async def consultar_rag(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Função para consulta RAG usando o LLM."""
    query = " ".join(context.args)  # Pega o texto após o comando, ex: /consultar ferias
    user_id = update.effective_user.id

    if not query:
        await update.message.reply_text(
            "Por favor, use: `/consultar sua pergunta`",
        )
        return

    logger.info(
        f"Comando /consultar de {update.effective_user.username} ({user_id}) com a query: '{query}'"
    )
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.TYPING
    )

    global rag_system
    try:
        # 1. Inicializa o sistema RAG, se ainda não estiver inicializado
        if rag_system is None:
            await update.message.reply_text(
                "Inicializando sistema RAG (pode demorar na primeira vez)..."
            )
            s3_client = S3Client()
            rag_system = RAGSystem()
            rag_system.setup_from_s3(s3_client)
            await update.message.reply_text(
                "Sistema RAG inicializado com sucesso! Consultando..."
            )

        # 2. Gera a resposta usando o LLM
        current_context = get_current_context(user_id)
        response = rag_system.generate_answer(query, current_context)
        update_context_from_response(user_id, query, response)

        log_to_cloudwatch(f"Consulta RAG: {query}")
        await update.message.reply_text(response, parse_mode="Markdown")

    except Exception as e:
        logger.error(f"Erro na consulta RAG com LLM: {e}")
        log_to_cloudwatch(f"Erro: {e}")
        await update.message.reply_text(f"Erro ao processar a consulta: {e}")


async def handle_message(update, context):
    logger.info(
        f"Recebida mensagem: '{update.message.text}' de {update.effective_user.username} ({update.effective_user.id})"
    )
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.TYPING
    )

    message = update.message.text.lower()

    if any(
        word in message
        for word in ["oi", "olá", "ola", "hey", "bom dia", "boa tarde", "boa noite"]
    ):
        response = "Olá! Sou seu **Consultor Jurídico**! 🤖⚖️\n\n"
        response += (
            "Sou especialista em **direito trabalhista** e posso ajudar com:\n\n"
        )
        response += "• Contratos de trabalho\n"
        response += "• Rescisões\n"
        response += "• Férias e licenças\n"
        response += "• Direitos do trabalhador\n"
        response += "• Processos trabalhistas\n\n"

        response += "Use `/consultar sua pergunta` para obter uma resposta detalhada!"
        await update.message.reply_text(response, parse_mode="Markdown")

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
            "Não entendi bem. Use `/consultar sua pergunta` para uma resposta jurídica ou `/ajuda` para ver comandos!",
            parse_mode="Markdown",
        )


def main():
    logger.info("Iniciando o bot...")
    setup_cloudwatch()
    log_to_cloudwatch("Bot iniciado")
    application = ApplicationBuilder().token(os.getenv("BOT_TOKEN")).build()

    application.add_handler(CommandHandler("inicio", inicio))
    application.add_handler(CommandHandler("listar", listar_arquivos))
    application.add_handler(CommandHandler("status", status_s3))
    application.add_handler(CommandHandler("ajuda", ajuda))

    application.add_handler(CommandHandler("consultar", consultar_rag))

    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    application.run_polling()


if __name__ == "__main__":
    main()
