

import os
import sys
import shutil
import boto3
from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain.embeddings.base import Embeddings
from config import (
    AWS_REGION,
    AWS_PROFILE,
    S3_BUCKET,
    S3_PREFIX,
    CHROMA_DIR,
    MAX_CHUNK_SIZE,
    CHUNK_OVERLAP,
)
from aws_bedrock import embed_texts



class BedrockTitanEmbeddings(Embeddings):
    

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return embed_texts(texts)

    def embed_query(self, text: str) -> list[float]:
        return embed_texts([text])[0]


def download_from_s3():
    
    print(f"Baixando PDFs de s3://{S3_BUCKET}/{S3_PREFIX}...")

    if AWS_PROFILE:
        session = boto3.Session(profile_name=AWS_PROFILE)
        s3_client = session.client("s3", region_name=AWS_REGION)
    else:
        s3_client = boto3.client("s3", region_name=AWS_REGION)

    response = s3_client.list_objects_v2(Bucket=S3_BUCKET, Prefix=S3_PREFIX)

    if "Contents" not in response:
        print("❌ Nenhum arquivo encontrado no S3!")
        return

    dataset_dir = Path("dataset")
    dataset_dir.mkdir(exist_ok=True)

    count = 0
    for obj in response["Contents"]:
        key = obj["Key"]

        if key.endswith("/"):
            continue

        if not key.lower().endswith(".pdf"):
            continue

        filename = key.split("/")[-1]
        local_path = dataset_dir / filename

        print(f"  -> {filename}")
        s3_client.download_file(S3_BUCKET, key, str(local_path))
        count += 1

    print(f"OK - {count} arquivo(s) baixado(s) com sucesso!\n")



def index_pdfs():
    
    dataset_dir = Path("dataset")

    pdf_files = list(dataset_dir.glob("*.pdf"))

    if not pdf_files:
        print("ERRO: Nenhum arquivo PDF encontrado em ./dataset/")
        print("   Execute: python ingest.py --from-s3")
        return

    print(f"Encontrados {len(pdf_files)} PDF(s) para indexar")


    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=MAX_CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
    )

    all_chunks = []

    for pdf_path in pdf_files:
        print(f"  Processando {pdf_path.name}...")

        loader = PyPDFLoader(str(pdf_path))
        pages = loader.load()

        for page in pages:
            page.metadata["source_file"] = pdf_path.name

        chunks = text_splitter.split_documents(pages)
        all_chunks.extend(chunks)

        print(f"     OK - {len(chunks)} chunk(s) criado(s)")

    print(f"\nTotal de chunks: {len(all_chunks)}")


    print(f"Criando indice no ChromaDB ({CHROMA_DIR})...")

    embeddings = BedrockTitanEmbeddings()

    vectorstore = Chroma.from_documents(
        documents=all_chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DIR,
    )

    vectorstore.persist()

    print("OK - Indexacao concluida com sucesso!\n")



def reindex():
    
    chroma_path = Path(CHROMA_DIR)

    if chroma_path.exists():
        print(f"Removendo indice antigo ({CHROMA_DIR})...")
        shutil.rmtree(chroma_path)
        print("OK - Indice removido!\n")

    index_pdfs()



def main():
 
    print("=" * 60)
    print("JURIDICO RAG BOT - Ingestao de Dados")
    print("=" * 60 + "\n")

    if len(sys.argv) > 1:
        arg = sys.argv[1]

        if arg == "--from-s3":
            download_from_s3()
            index_pdfs()

        elif arg == "--reindex":
            reindex()

        else:
            print(f"ERRO: Argumento desconhecido: {arg}")
            print("\nUso:")
            print("  python ingest.py              -> indexa ./dataset/")
            print("  python ingest.py --from-s3    -> baixa do S3 e indexa")
            print("  python ingest.py --reindex    -> apaga e recria indice")
            sys.exit(1)
    else:
        index_pdfs()

    print("Pronto! Agora voce pode rodar o bot: python app.py")


if __name__ == "__main__":
    main()
