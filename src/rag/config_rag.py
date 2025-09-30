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
            model_kwargs={"temperature": 0.1, "maxTokenCount": 1024},
            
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
                    file_name = os.path.basename(obj["Key"])
                    doc.metadata["case"] = file_name if file_name else "unknown_file"
                    
                documents.extend(docs)

                os.remove(temp_file)

        return documents
    
    # criação da base vetorial, divisao em chunks, embeddings, também para a indexação dos documentos.
    def create_vectorstore(self, documents: List[Document]):
        texts = self.text_splitter.split_documents(documents)

        # 🚨 Remova o índice antigo antes de criar um novo
        PERSIST_DIR = "./chroma_db"
        if os.path.exists(PERSIST_DIR):
            try:
                # Importar 'shutil' no topo do arquivo é obrigatório
                shutil.rmtree(PERSIST_DIR) 
                logger.info(f"Índice antigo removido: {PERSIST_DIR}")
            except Exception as e:
                logger.error(f"Erro ao remover índice antigo: {e}")
                
        self.vectorstore = Chroma.from_documents(
            documents=texts, embedding=self.embeddings, persist_directory=PERSIST_DIR
        )

    def search(self, query: str, k: int = 3) -> List[Document]:
        if not self.vectorstore:
            raise ValueError("Vectorstore não foi criada")

        return self.vectorstore.similarity_search(query, k=k)
    
    def generate_answer(self, query: str) -> str:
        if not self.vectorstore:
            raise ValueError("Vectorstore não foi criada")

        
        prompt_template = """
        Você é um **Consultor Jurídico** especialista em **Direito Trabalhista** no Brasil.

        **Instruções Cruciais (Siga à risca):**
        1.  Analise o contexto fornecido abaixo.
        2.  Responda à pergunta do usuário **SOMENTE** se a resposta puder ser **direta e inequivocamente** verificada nos documentos.
        3.  **Elabore sua resposta detalhadamente, combinando e sintetizando** todas as informações relevantes que encontrar nos documentos de contexto.
        4.  Se a informação não estiver presente, ou se for ambígua, responda **APENAS** com a frase: "Não encontrei informações suficientes nos documentos jurídicos para responder."

        Contexto:
        {context}

        Pergunta do usuário: {input}

        Resposta detalhada:"""
        
       
        PROMPT = PromptTemplate(
            template=prompt_template, 
            input_variables=["context", "input"] 
        )
    
        document_chain = create_stuff_documents_chain(self.llm, PROMPT)
        retrieval_chain = create_retrieval_chain(
            self.vectorstore.as_retriever(k=3), 
            document_chain
        )

        result = retrieval_chain.invoke({"input": query})
        
        full_response = result["answer"].strip()
        
        response = full_response.split('\n')[0].strip()
        
        if "Pergunta do usuário:" in response or "Resposta:" in response:
             response = ""
        if not response:
             response = "Não encontrei informações específicas sobre isso nos documentos jurídicos."
        sources = set(
            doc.metadata.get("case", "Desconhecido")
            for doc in result["context"]
        )

        sources_list = [s for s in sources if s not in ["unknown", "Desconhecido"]]
        
        final_output = response
        final_output += "\n\n**Fontes Consultadas:** " + ", ".join(sources_list)

        return final_output

    def setup_from_s3(self, s3_client):
        documents = self.load_documents_from_s3(s3_client)
        self.create_vectorstore(documents)