import boto3
import os
from dotenv import load_dotenv

load_dotenv()


class S3Client:
    def __init__(self):

        try:
            # estava tendo erros com autenticacao, entao coloquei esse try-except
            self.s3_client = boto3.client("s3")
        except Exception:

            aws_key = os.getenv("AWS_ACCESS_KEY_ID")
            aws_secret = os.getenv("AWS_SECRET_ACCESS_KEY")

            if aws_key and aws_secret:
                self.s3_client = boto3.client(
                    "s3",
                    aws_access_key_id=aws_key,
                    aws_secret_access_key=aws_secret,
                    region_name=os.getenv("AWS_REGION", "us-east-1"),
                )
            else:
                raise Exception("Nenhuma credencial AWS encontrada")

        self.bucket_name = os.getenv("S3_BUCKET_NAME")

    def upload_file(self, file_path, object_name):
        self.s3_client.upload_file(file_path, self.bucket_name, object_name)
        print(f"Arquivo {file_path} enviado para S3")

    def list_objects(self):
        response = self.s3_client.list_objects_v2(Bucket=self.bucket_name)
        return response.get("Contents", [])

    def download_file(self, object_name, file_path):
        self.s3_client.download_file(self.bucket_name, object_name, file_path)
        print(f"Arquivo {object_name} baixado para {file_path}")
