import os
import boto3
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

s3 = boto3.client("s3", region_name=AWS_REGION)

meu_bucket = "chatbot-juridico-dataset-squad4"
prefix = "juridicos/"