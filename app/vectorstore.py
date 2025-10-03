import boto3
from langchain_chroma import Chroma
from langchain_aws import BedrockEmbeddings
from .config import AWS_REGION

CHROMA_PATH = "chroma_db" # Padronizado para corresponder ao script de ingestão

def criar_vector_store():
    print("Carregando base de dados vetorial existente...")

    bedrock_client = boto3.client(
        service_name="bedrock-runtime",
        region_name=AWS_REGION
    )

    embeddings = BedrockEmbeddings(
        model_id="amazon.titan-embed-text-v2:0",
        client=bedrock_client
    )

    vector_store = Chroma(
        # O caminho aqui precisa ser relativo ao WORKDIR do Docker, que será /app
        persist_directory=f'/app/{CHROMA_PATH}',
        embedding_function=embeddings
    )

    print("✅ Base de dados vetorial carregada.")
    return vector_store