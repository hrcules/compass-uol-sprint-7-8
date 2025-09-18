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
sys.path.append('src')

from aws.config_s3 import S3Client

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
    
    await update.message.reply_text(message, parse_mode='Markdown')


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
        await update.message.reply_text("Erro ao acessar S3, verifique suas credenciais.")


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
        
        await update.message.reply_text(message, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Erro no status S3: {e}")
        message = f"**Status S3**\n\n"
        message += f"Conexão: ERRO\n"
        message += f"Verifique credenciais AWS"
        await update.message.reply_text(message, parse_mode='Markdown')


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
    
    await update.message.reply_text(message, parse_mode='Markdown')


async def handle_message(update, context):
    logger.info(
        f"Recebida mensagem: '{update.message.text}' de {update.effective_user.username} ({update.effective_user.id})"
    )
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id, action=ChatAction.TYPING
    )
    await update.message.reply_text("This is a test bot")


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
