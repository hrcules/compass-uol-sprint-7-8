
import logging
import subprocess
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from telegram.constants import ParseMode
from config import TELEGRAM_BOT_TOKEN, LOG_GROUP
import rag


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)

try:
    import watchtower

    logger.addHandler(
        watchtower.CloudWatchLogHandler(log_group=LOG_GROUP)
    )
    logger.info("✅ CloudWatch Logs habilitado")
except Exception as e:
    logger.warning(f"⚠️ CloudWatch Logs não disponível: {e}")
    logger.info("📝 Usando apenas stdout para logs")


# ========== COMANDOS DO BOT ==========

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    
    welcome_text = """👋 *Olá! Sou o Bot Jurídico RAG*

Faça perguntas sobre os documentos jurídicos e eu vou buscar as respostas para você!

*Comandos disponíveis:*
/start - Mostra esta mensagem
/help - Como usar o bot
/reindex - Reindexar documentos (admin)

*Como usar:*
Basta enviar sua pergunta em texto normal. Exemplo:
"Qual o prazo do artigo 5º?"
"""
    await update.message.reply_text(welcome_text, parse_mode=ParseMode.MARKDOWN)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
   
    help_text = """📚 *Como usar o Bot Jurídico*

*Faça perguntas diretas:*
• Qual o prazo previsto na lei X?
• O que diz o artigo Y sobre Z?
• Como funciona o processo de W?

*Dicas:*
✅ Seja específico na pergunta
✅ Mencione artigos, leis ou temas
✅ Aguarde alguns segundos para a resposta

*O que o bot faz:*
1️⃣ Busca nos documentos jurídicos indexados
2️⃣ Encontra os trechos mais relevantes
3️⃣ Gera uma resposta com base nos documentos
4️⃣ Cita as fontes (arquivo e página)
"""
    await update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)


async def reindex_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
 
    await update.message.reply_text("🔄 Iniciando reindexação dos documentos...")

    try:
        result = subprocess.run(
            ["python", "ingest.py", "--reindex"],
            capture_output=True,
            text=True,
            timeout=300,  
        )

        if result.returncode == 0:
            await update.message.reply_text(
                "✅ Reindexação concluída com sucesso!\n\n"
                "Agora você pode fazer novas perguntas."
            )
        else:
            await update.message.reply_text(
                f"❌ Erro na reindexação:\n```\n{result.stderr[:500]}\n```",
                parse_mode=ParseMode.MARKDOWN,
            )

    except subprocess.TimeoutExpired:
        await update.message.reply_text(
            "⏰ Timeout: reindexação demorou mais de 5 minutos"
        )
    except Exception as e:
        await update.message.reply_text(f"❌ Erro: {str(e)}")



async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
   
    question = update.message.text.strip()

    if not question:
        await update.message.reply_text("❌ Por favor, envie uma pergunta.")
        return

    await update.message.reply_text("🔍 Buscando nos documentos...")

    logger.info(f"Pergunta recebida: {question}")

    try:
        result = rag.answer(question)

        answer_text = result["answer"]
        sources = result["sources"]

       
        response = f"*Resposta:*\n{answer_text}\n\n"

        if sources:
            response += "*📑 Fontes:*\n"
            for source in sources:
                response += f"• {source}\n"

        if len(response) > 4000:
            parts = [response[i:i+4000] for i in range(0, len(response), 4000)]
            for part in parts:
                await update.message.reply_text(part, parse_mode=ParseMode.MARKDOWN)
        else:
            await update.message.reply_text(response, parse_mode=ParseMode.MARKDOWN)

        logger.info(f"Resposta enviada com sucesso")

    except Exception as e:
        logger.error(f"Erro ao processar pergunta: {e}", exc_info=True)
        await update.message.reply_text(
            f"❌ Desculpe, ocorreu um erro ao processar sua pergunta:\n{str(e)}"
        )



async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
   
    logger.error(f"Erro: {context.error}", exc_info=context.error)

    if update and update.message:
        await update.message.reply_text(
            "❌ Ocorreu um erro inesperado. Tente novamente mais tarde."
        )

def main():
    
    print("=" * 60)
    print("JURIDICO RAG BOT - Iniciando...")
    print("=" * 60)

    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("reindex", reindex_command))

    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    application.add_error_handler(error_handler)

    print("OK - Bot iniciado! Aguardando mensagens...")
    print("   Pressione Ctrl+C para parar\n")

    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
