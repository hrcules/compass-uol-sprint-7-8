import os
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

# Configurações AWS
AWS_PROFILE = os.getenv("AWS_PROFILE", "default")
BEDROCK_REGION = os.getenv("BEDROCK_REGION", "us-east-1")
S3_BUCKET = os.getenv("S3_BUCKET", "meu-bucket-juridico")

# Configuração Telegram
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")