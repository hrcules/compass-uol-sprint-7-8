import boto3
import os
import zipfile
import glob
from dotenv import load_dotenv
import logging

load_dotenv()
logger = logging.getLogger(__name__)

class S3Client:
    def __init__(self):
        try:
            # estava tendo erros com autenticacao, entao coloquei esse try-except
            self.s3_client = boto3.client("s3")
        except Exception:

            aws_key = os.getenv("AWS_ACCESS_KEY_ID")
            aws_secret = os.getenv("AWS_SECRET_ACCESS_KEY")
            aws_token = os.getenv("AWS_SESSION_TOKEN") 

            if aws_key and aws_secret:
                self.s3_client = boto3.client(
                    "s3",
                    aws_access_key_id=aws_key,
                    aws_secret_access_key=aws_secret,
                    aws_session_token=aws_token,
                    region_name=os.getenv("AWS_REGION", "us-east-1"),
                )
            else:
                raise Exception("Nenhuma credencial AWS encontrada")

        self.bucket_name = os.getenv("S3_BUCKET_NAME")

    def upload_file(self, file_path, object_name):
        self.s3_client.upload_file(file_path, self.bucket_name, object_name)

    def list_objects(self):
        response = self.s3_client.list_objects_v2(Bucket=self.bucket_name)
        return response.get("Contents", [])

    def download_file(self, object_name, file_path):
        self.s3_client.download_file(self.bucket_name, object_name, file_path)
        print(f"Arquivo {object_name} baixado para {file_path}")

    def process_dataset(self):
        zip_path = "dataset/juridicos.zip"
        extract_path = "dataset/"

        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(extract_path)

        pdf_files = glob.glob("dataset/**/*.pdf", recursive=True)

        for pdf_path in pdf_files:
            s3_key = pdf_path.replace("\\", "/")
            self.upload_file(pdf_path, s3_key)

        print(f"Dataset processado: {len(pdf_files)} documentos")
