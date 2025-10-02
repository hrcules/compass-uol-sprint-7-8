import logging
import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

def setup_logging():
    """Configura o logging básico para o projeto."""
    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO,
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)

def get_bot_token() -> str | None:
    """Carrega as variáveis de ambiente e retorna o token do bot."""
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        logging.error("TOKEN DO BOT NÃO ENCONTRADO! Verifique o ficheiro .env")
    return token

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Envia uma mensagem de boas-vindas ao usar o comando /start."""
    user = update.effective_user
    welcome_message = (
        f"Olá, {user.first_name}! 👋\n\n"
        "Bem-vindo ao nosso bot. Atualmente, estou em fase de desenvolvimento. "
        "Em breve, terei muitas funcionalidades!"
    )
    await update.message.reply_html(welcome_message)
    logging.info(f"Comando /start recebido de {user.username}")

async def in_development_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Responde a qualquer outra mensagem com um aviso de 'em desenvolvimento'."""
    await update.message.reply_text(
        "Obrigado pelo seu contato! No momento, este bot está em desenvolvimento e ainda não consigo processar pedidos. Volte em breve!"
    )

def main() -> None:
    """Função principal que inicializa e executa o bot."""
    setup_logging()

    BOT_TOKEN = get_bot_token()
    if not BOT_TOKEN:
        return

    application = ApplicationBuilder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, in_development_handler)
    )

    print("\n✅ Bot online! Pressione Ctrl+C para parar.\n")
    application.run_polling()

if __name__ == "__main__":
    main()