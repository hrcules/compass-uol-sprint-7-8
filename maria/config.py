

import os
from dotenv import load_dotenv

load_dotenv()


AWS_REGION = os.getenv("AWS_REGION", "us-east-1")

AWS_PROFILE = os.getenv("AWS_PROFILE")

S3_BUCKET = os.getenv("S3_BUCKET", "meu-bucket-juridico")

S3_PREFIX = os.getenv("S3_PREFIX", "dataset/")


CHROMA_DIR = os.getenv("CHROMA_DIR", ".chroma")

EMBEDDINGS_MODEL_ID = os.getenv("EMBEDDINGS_MODEL_ID", "amazon.titan-embed-text-v2:0")

LLM_MODEL_ID = os.getenv("LLM_MODEL_ID", "amazon.titan-text-premier-v1:0")


MAX_CHUNK_SIZE = int(os.getenv("MAX_CHUNK_SIZE", "1000"))

CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "150"))


TOP_K = int(os.getenv("TOP_K", "4"))

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == "COLOQUE_AQUI":
    raise ValueError(
        "❌ TELEGRAM_BOT_TOKEN não configurado! "
        "Copie .env.example para .env e preencha o token do bot."
    )


LOG_GROUP = os.getenv("LOG_GROUP", "/juridico-rag-bot")
