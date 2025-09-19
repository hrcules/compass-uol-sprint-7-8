import os
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import BedrockEmbeddings
from app.config import S3_BUCKET, BEDROCK_REGION
import boto3

# Carregar documentos PDF de forma recursiva
def carregar_documentos(caminho_dataset: str = "./app/dataset"):
    docs = []
    for root, _, files in os.walk(caminho_dataset):
        for file in files:
            if file.endswith(".pdf"):
                loader = PyPDFLoader(os.path.join(root, file))
                docs.extend(loader.load())
    return docs

# Criar embeddings com Bedrock
def criar_embeddings():
    return BedrockEmbeddings(
        client=boto3.client("bedrock-runtime", region_name=BEDROCK_REGION)
    )

# Criar ou carregar base Chroma
def criar_base_vetorial(docs, persist_directory="./chroma_db"):
    embeddings = criar_embeddings()
    db = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        persist_directory=persist_directory
    )
    db.persist()
    return db

def carregar_base_vetorial(persist_directory="./chroma_db"):
    embeddings = criar_embeddings()
    db = Chroma(
        embedding_function=embeddings,
        persist_directory=persist_directory
    )
    return db