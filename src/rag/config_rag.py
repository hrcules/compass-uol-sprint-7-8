import os
from typing import List
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import Chroma
from langchain_aws import BedrockEmbeddings
from langchain.document_loaders import PyPDFLoader
from langchain.schema import Document


class RAGSystem:
    def __init__(self):
        self.embeddings = BedrockEmbeddings(
            model_id="amazon.titan-embed-text-v1", region_name="us-east-1"
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, chunk_overlap=200
        )
        self.vectorstore = None
    # carregamento dos documentos do s3
    def load_documents_from_s3(self, s3_client) -> List[Document]:
        documents = []
        objects = s3_client.list_objects()

        for obj in objects:
            if obj["Key"].endswith(".pdf"):

                temp_file = f"temp_{os.path.basename(obj['Key'])}"
                s3_client.download_file(obj["Key"], temp_file)

                loader = PyPDFLoader(temp_file)
                docs = loader.load()

                for doc in docs:
                    doc.metadata["source"] = obj["Key"]
                    doc.metadata["case"] = (
                        obj["Key"].split("/")[1] if "/" in obj["Key"] else "unknown"
                    )

                documents.extend(docs)

                os.remove(temp_file)

        return documents

    # criação da base vetorial, divisao em chunks, embeddings.
    def create_vectorstore(self, documents: List[Document]):
        texts = self.text_splitter.split_documents(documents)

        self.vectorstore = Chroma.from_documents(
            documents=texts, embedding=self.embeddings, persist_directory="./chroma_db"
        )

    def search(self, query: str, k: int = 3) -> List[Document]:
        if not self.vectorstore:
            raise ValueError("Vectorstore não foi criada")

        return self.vectorstore.similarity_search(query, k=k)

    def setup_from_s3(self, s3_client):
        documents = self.load_documents_from_s3(s3_client)
        self.create_vectorstore(documents)
