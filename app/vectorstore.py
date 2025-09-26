import os
import boto3
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_aws import BedrockEmbeddings
from .bucket_s3 import carregar_documentos
from .config import AWS_REGION, AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_SESSION_TOKEN

def criar_vector_store():
    persist_dir = "vector_store/chroma/"

    embeddings = BedrockEmbeddings(
    model_id="amazon.titan-embed-text-v2:0",
    client=boto3.client(
        service_name="bedrock-runtime",
        region_name=AWS_REGION,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        aws_session_token=AWS_SESSION_TOKEN
    )
)

    if os.path.exists(persist_dir):
        print("⚠️ Usando índice já existente em", persist_dir)
        return Chroma(
            persist_directory=persist_dir,
            embedding_function=embeddings
        )
    else:
        print("🚀 Criando novo índice...")
        documents = carregar_documentos()
        print(f"📂 Documentos carregados: {len(documents)}")
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=10000,
            chunk_overlap=100,
            separators=["\n\n", "\n"]
        )

        docs = text_splitter.split_documents(documents)
        print(f"✂️ Documentos após split: {len(docs)}")

        return Chroma.from_documents(
            documents = docs,
            embedding = embeddings,
            persist_directory = persist_dir
        )