import logging
import boto3
import traceback
import re
import chromadb
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from langchain.vectorstores import Chroma
from langchain_aws import BedrockEmbeddings
from langchain_community.chat_models import BedrockChat
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain_core.prompts import ChatPromptTemplate
from src.config import (
    BOT_TOKEN, PASTA_PERSISTENTE_DB, MODELO_EMBEDDINGS, MODELO_LLM,
    LLM_TEMPERATURE, AWS_REGION_NAME
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

session = boto3.Session()
bedrock_client = session.client(service_name='bedrock-runtime', region_name=AWS_REGION_NAME)
bedrock_embeddings = BedrockEmbeddings(client=bedrock_client, model_id=MODELO_EMBEDDINGS)
llm = BedrockChat(
    client=bedrock_client,
    model_id=MODELO_LLM,
    model_kwargs={"maxTokenCount": 512, "temperature": LLM_TEMPERATURE}
)
prompt_template = """
Você é um motor de busca inteligente que analisa um CONTEXTO para responder uma PERGUNTA. Sua única tarefa é extrair a resposta exata.
- Responda de forma absolutamente literal e com o mínimo de palavras possível.
- NUNCA elabore, explique ou adicione qualquer informação que não seja a resposta direta.
- Se a resposta não estiver explicitamente no CONTEXTO, responda APENAS com a frase: "Não encontrei essa informação nos documentos."
- Não inicie a resposta com "De acordo com o contexto..." ou frases semelhantes. Vá direto ao ponto.

CONTEXTO:
{context}

PERGUNTA: {question}
RESPOSTA DIRETA:
"""
PROMPT = PromptTemplate(template=prompt_template, input_variables=["context", "question"])


qa_chain = RetrievalQA.from_chain_type(
    llm=llm,
    chain_type="stuff",
    retriever=Chroma(persist_directory=PASTA_PERSISTENTE_DB, embedding_function=bedrock_embeddings).as_retriever(),
    chain_type_kwargs={"prompt": PROMPT}
)
logger.info("Componentes de IA inicializados com sucesso.")

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_html(f"Olá, {user.first_name}! 👋 Pode perguntar.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action=ChatAction.TYPING)
    user_message = update.message.text
    try:
        match = re.search(r'([a-zA-Z]{2,3}\d{6,})', user_message, re.IGNORECASE)
        
        # LÓGICA DE PRECISÃO (ACESSO DIRETO)
        if match:
            id_processo_encontrado = match.group(1).upper()
            logger.info(f"ID detectado: {id_processo_encontrado}. Usando busca de Acesso Direto.")
            
            query_vector = bedrock_embeddings.embed_query(user_message)
            
            client = chromadb.PersistentClient(path=PASTA_PERSISTENTE_DB)
            collection = client.get_collection(name="langchain")
            
            results = collection.query(
                query_embeddings=[query_vector],
                n_results=4,
                where={"id_processo": id_processo_encontrado}
            )
            
            documentos_encontrados = results.get('documents', [[]])[0]
            if not documentos_encontrados:
                await update.message.reply_text("Não encontrei informações para este processo específico.")
                return

            contexto_combinado = "\n\n".join(documentos_encontrados)
            prompt_final = PROMPT.format(context=contexto_combinado, question=user_message)
            resposta_final = llm.invoke(prompt_final)
            await update.message.reply_text(resposta_final.content)

        # LÓGICA PARA PERGUNTAS GERAIS 
        else:
            logger.info("Nenhum ID de processo detectado. Usando busca geral.")
            resposta = qa_chain.invoke(user_message)
            await update.message.reply_text(resposta.get('result', "Não encontrei uma resposta."))

    except Exception as e:
        logger.error(f"Erro ao processar pergunta: {e}", exc_info=True)
        traceback.print_exc()
        await update.message.reply_text("Ocorreu um erro ao buscar a resposta.")

def main() -> None:
    if not BOT_TOKEN:
        logger.error("TOKEN DO BOT NÃO ENCONTRADO!")
        return
    application = ApplicationBuilder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    logging.info("Iniciando o bot em modo webhook na porta 8080...")
    print("\n✅ Bot online em modo Webhook! A aplicação está a ouvir na porta 8080.\n")
    application.run_webhook(
        listen="0.0.0.0",
        port=8080,
        url_path=BOT_TOKEN,
        webhook_url=f"https://c7v7j3n8j3.execute-api.us-east-1.amazonaws.com/{BOT_TOKEN}"
    )

if __name__ == "__main__":
    main()