import os
import boto3
import shutil
import sys
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_aws import BedrockEmbeddings
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))
from app.bucket_s3 import carregar_documentos
from app.config import AWS_REGION

CHROMA_PATH = "chroma_db"

def main():
    print("--- INICIANDO PROCESSO DE INGESTÃO ---")

    documents = carregar_documentos()
    if not documents:
        print("Nenhum documento para processar. Encerrando.")
        return
    print(f"Documentos carregados: {len(documents)}")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        separators=["\n\n", "\n", ".", " "]
    )
    docs = text_splitter.split_documents(documents)
    print(f"Documentos divididos em {len(docs)} chunks.")

    bedrock_client = boto3.client(service_name="bedrock-runtime", region_name=AWS_REGION)
    embeddings = BedrockEmbeddings(
        model_id="amazon.titan-embed-text-v2:0",
        client=bedrock_client
    )

    print("Gerando embeddings e criando a base de dados. Isso pode demorar...")
    if os.path.exists(CHROMA_PATH):
        print(f"Apagando base de dados antiga em {CHROMA_PATH}")
        shutil.rmtree(CHROMA_PATH)

    vector_store = Chroma.from_documents(
        documents=docs,
        embedding=embeddings,
        persist_directory=CHROMA_PATH
    )
    print(f"Base de dados criada com sucesso em '{CHROMA_PATH}'.")
    print("--- PROCESSO DE INGESTÃO FINALIZADO ---")

if __name__ == '__main__':
    main()