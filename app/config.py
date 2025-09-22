import os
from dotenv import load_dotenv

# Carrega variáveis do .env
load_dotenv()

# AWS
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
S3_BUCKET = os.getenv("S3_BUCKET")

# Bedrock
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "amazon.titan-embed-text-v1")
BEDROCK_LLM_MODEL = os.getenv("BEDROCK_LLM_MODEL", "amazon.titan-text-express-v1")

# Caminhos locais
DATASET_DIR = os.getenv("DATASET_DIR", "dataset/juridicos")
CHROMA_DIR = os.getenv("CHROMA_DIR", "chroma_db")

# Telegram
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")