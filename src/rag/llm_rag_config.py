import os

import shutil
import logging

from typing import List
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import Chroma
from langchain_aws import BedrockEmbeddings, BedrockLLM
from langchain.document_loaders import PyPDFLoader
from langchain.schema import Document

from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains.retrieval import create_retrieval_chain
from langchain.prompts import PromptTemplate

logger = logging.getLogger(__name__)


class RAGSystem:
    def __init__(self):
        self.embeddings = BedrockEmbeddings(
            model_id="amazon.titan-embed-text-v1", region_name="us-east-1"
        )
        self.llm = BedrockLLM(
            model_id="amazon.titan-text-express-v1",
            region_name="us-east-1",
            model_kwargs={"temperature": 0.2, "maxTokenCount": 800},
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=6000, chunk_overlap=500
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
                    file_name = os.path.basename(obj["Key"])
                    doc.metadata["case"] = file_name if file_name else "unknown_file"

                documents.extend(docs)

                os.remove(temp_file)

        return documents

    # criação da base vetorial, divisao em chunks, embeddings, também para a indexação dos documentos.
    def create_vectorstore(self, documents: List[Document]):
        texts = self.text_splitter.split_documents(documents)

        PERSIST_DIR = "./chroma_db"
        if os.path.exists(PERSIST_DIR):
            try:

                shutil.rmtree(PERSIST_DIR)
                logger.info(f"Índice antigo removido: {PERSIST_DIR}")
            except Exception as e:
                logger.error(f"Erro ao remover índice antigo: {e}")

        self.vectorstore = Chroma.from_documents(
            documents=texts, embedding=self.embeddings, persist_directory=PERSIST_DIR
        )

    def generate_answer(self, query: str) -> str:
        if not self.vectorstore:
            raise ValueError("Vectorstore não foi criada")



        prompt_template = """
Você é um assistente jurídico. Responda APENAS com base nos documentos fornecidos.
Seja preciso e completo. Para números de processo, sempre informe o número completo.
Não repita a pergunta na resposta.

Documentos:
{context}

Pergunta: {input}

Resposta:"""

        PROMPT = PromptTemplate(
            template=prompt_template, input_variables=["context", "input"]
        )

        document_chain = create_stuff_documents_chain(self.llm, PROMPT)
        retriever = self.vectorstore.as_retriever(
            search_type="mmr", search_kwargs={"k": 4, "fetch_k": 10, "lambda_mult": 0.6}
        )
        retrieval_chain = create_retrieval_chain(retriever, document_chain)

        try:
            result = retrieval_chain.invoke({"input": query})
            full_response = result.get("answer", "").strip()

            if "Sorry" in full_response or "unable to respond" in full_response:
                full_response = "Não foi possível processar sua consulta no momento. Tente reformular a pergunta."

            if "Pergunta:" in full_response:

                if "Resposta direta:" in full_response:
                    parts = full_response.split("Resposta direta:")
                    full_response = parts[-1].strip()
                elif "Resposta:" in full_response:
                    parts = full_response.split("Resposta:")
                    full_response = parts[-1].strip()
                else:

                    lines = full_response.split("\n")
                    clean_lines = [
                        line
                        for line in lines
                        if not line.startswith("Pergunta:") and line.strip()
                    ]
                    full_response = " ".join(clean_lines).strip()

        except Exception as e:
            logger.error(f"Erro na geração de resposta: {e}")
            full_response = "Erro ao processar consulta. Tente novamente."

        if full_response:

            if full_response.startswith(("Pergunta:", "Histórico")):
                full_response = "Não foi possível encontrar informações específicas sobre essa consulta."

            full_response = " ".join(full_response.split())

            if full_response and not full_response.endswith((".", "!", "?")):
                full_response += "."

        # Adiciona as fontes consultadas.
        sources = {
            doc.metadata.get("case", "Desconhecido")
            for doc in result.get("context", [])
        }

        if sources:
            sources_text = "\n\nFontes Consultadas: " + ", ".join(sorted(list(sources)))
            full_response += sources_text

        return full_response

    def setup_from_s3(self, s3_client):
        documents = self.load_documents_from_s3(s3_client)
        self.create_vectorstore(documents)