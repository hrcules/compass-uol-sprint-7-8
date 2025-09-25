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
    message += "`/ajuda` - Comandos disponíveis\n"

    await update.message.reply_text(message, parse_mode="Markdown")


# RAG
rag_system = None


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
        response += "Use `/ajuda` para ver todos os comandos disponíveis!"
        await update.message.reply_text(response, parse_mode="Markdown")

    elif any(
        word in message
        for word in ["assunto", "domina", "especialidade", "área", "conhece"]
    ):
        await update.message.reply_text(
            "Sou especialista em **direito trabalhista**! Posso ajudar com:\n\n• Contratos de trabalho\n• Rescisões\n• Férias e licenças\n• Direitos do trabalhador\n• Processos trabalhistas",
            parse_mode="Markdown",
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

    elif "?" in message or any(
        word in message
        for word in [
            "como",
            "qual",
            "quando",
            "onde",
            "posso",
            "devo",
            "direito",
            "contrato",
            "rescisão",
            "férias",
            "trabalhador",
        ]
    ):

        global rag_system
        try:
            if rag_system is None:
                await update.message.reply_text("Inicializando sistema... Aguarde.")
                s3_client = S3Client()
                rag_system = RAGSystem()
                rag_system.setup_from_s3(s3_client)

            results = rag_system.search(update.message.text, k=2)

            if results:
                response = f"**Sobre:** {update.message.text}\n\n"
                response += "**Encontrei nos documentos:**\n\n"

                for i, doc in enumerate(results, 1):
                    case = doc.metadata.get("case", "Desconhecido")
                    content = doc.page_content[:250].replace("\n", " ")
                    response += f"{i}. **Caso:** {case}\n"
                    response += f"**Conteúdo:** {content}...\n\n"
            else:
                response = (
                    "Não encontrei informações específicas sobre isso nos documentos."
                )

            await update.message.reply_text(response, parse_mode="Markdown")

        except Exception as e:
            logger.error(f"Erro na consulta automática: {e}")
            await update.message.reply_text(
                "Para consultas específicas, use `/consultar sua pergunta`",
                parse_mode="Markdown",
            )

    else:
        await update.message.reply_text(
            "Não entendi bem. Digite `/ajuda` para ver como posso ajudar você!",
            parse_mode="Markdown",
        )


def main():
    logger.info("Iniciando o bot...")
    application = ApplicationBuilder().token(os.getenv("BOT_TOKEN")).build()

    application.add_handler(CommandHandler("inicio", inicio))
    application.add_handler(CommandHandler("listar", listar_arquivos))
    application.add_handler(CommandHandler("status", status_s3))
    application.add_handler(CommandHandler("ajuda", ajuda))

    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    application.run_polling()


if __name__ == "__main__":
    main()
