import os
import boto3
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_aws import BedrockEmbeddings
from app.config import S3_BUCKET, DATASET_DIR, CHROMA_DIR, BEDROCK_MODEL_ID, AWS_REGION

# Cria cliente S3
s3 = boto3.client("s3", region_name=AWS_REGION)


def download_pdfs_from_s3():
    """Baixa todos os PDFs dentro de juridicos/ (inclusive subpastas)."""
    os.makedirs(DATASET_DIR, exist_ok=True)

    paginator = s3.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=S3_BUCKET, Prefix="juridicos/"):
        if "Contents" not in page:
            continue

        for obj in page["Contents"]:
            key = obj["Key"]
            if key.endswith(".pdf"):
                local_path = os.path.join(DATASET_DIR, os.path.basename(key))
                if not os.path.exists(local_path):
                    print(f"Baixando {key} -> {local_path}")
                    s3.download_file(S3_BUCKET, key, local_path)


def load_documents():
    """Carrega os PDFs baixados e retorna os documentos divididos."""
    docs = []
    for file in os.listdir(DATASET_DIR):
        if file.endswith(".pdf"):
            loader = PyPDFLoader(os.path.join(DATASET_DIR, file))
            docs.extend(loader.load())

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    return splitter.split_documents(docs)


def build_vectorstore():
    """Cria a base vetorial com embeddings no Chroma."""
    docs = load_documents()
    embeddings = BedrockEmbeddings(
        region_name=AWS_REGION, model_id=BEDROCK_MODEL_ID
    )
    vectordb = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        persist_directory=CHROMA_DIR
    )
    vectordb.persist()
    return vectordb


def get_vectorstore():
    """Carrega a base vetorial persistida."""
    embeddings = BedrockEmbeddings(
        region_name=AWS_REGION, model_id=BEDROCK_MODEL_ID
    )
    return Chroma(persist_directory=CHROMA_DIR, embedding_function=embeddings)