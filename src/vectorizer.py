import os
import boto3
import logging
from langchain_community.document_loaders import PyPDFDirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_aws import BedrockEmbeddings
from src.config import (
    PASTA_DATASET, PASTA_PERSISTENTE_DB, MODELO_EMBEDDINGS, CHUNK_SIZE, 
    CHUNK_OVERLAP, S3_BUCKET_NAME, AWS_REGION_NAME, AWS_PROFILE
)

logger = logging.getLogger(__name__)


session = boto3.Session(profile_name=AWS_PROFILE)


def baixar_arquivos_do_s3():
    if not S3_BUCKET_NAME:
        logger.warning("Bucket S3 não definido. Pulando download.")
        return
    logger.info(f"Baixando arquivos do bucket S3: {S3_BUCKET_NAME}")
    try:
    
        s3_resource = session.resource('s3', region_name=AWS_REGION_NAME)
        bucket = s3_resource.Bucket(S3_BUCKET_NAME)
        os.makedirs(PASTA_DATASET, exist_ok=True)
        
        for obj in bucket.objects.all():
            if obj.key.endswith('.pdf'):
                caminho_local = os.path.join(PASTA_DATASET, os.path.basename(obj.key))
                bucket.download_file(obj.key, caminho_local)
        logger.info("Download do S3 concluído.")
    except Exception as e:
        logger.error(f"Erro ao baixar do S3: {e}", exc_info=True)
        raise

def criar_base_vetorial():
    try:
        baixar_arquivos_do_s3()
       
        bedrock_client = session.client(service_name='bedrock-runtime', region_name=AWS_REGION_NAME)
        bedrock_embeddings = BedrockEmbeddings(client=bedrock_client, model_id=MODELO_EMBEDDINGS)

        if not os.path.exists(PASTA_DATASET) or not os.listdir(PASTA_DATASET):
            logger.error(f"Pasta '{PASTA_DATASET}' vazia. Abortando.")
            return

        loader = PyPDFDirectoryLoader(PASTA_DATASET)
        docs = loader.load()
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
        docs_split = text_splitter.split_documents(docs)

        Chroma.from_documents(
            docs_split,
            bedrock_embeddings,
            persist_directory=PASTA_PERSISTENTE_DB
        )
        logger.info(f"Base de dados salva em '{PASTA_PERSISTENTE_DB}'.")
    except Exception as e:
        logger.error(f"Falha ao criar base vetorial: {e}", exc_info=True)