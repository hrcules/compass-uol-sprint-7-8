import os
import boto3
from dotenv import load_dotenv

load_dotenv()

AWS_REGION = os.getenv("AWS_REGION")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

S3_BUCKET_NAME = os.getenv("S3_BUCKET_NAME")

meu_bucket = S3_BUCKET_NAME 

s3 = boto3.client("s3", region_name=AWS_REGION)

prefix = "juridicos/"