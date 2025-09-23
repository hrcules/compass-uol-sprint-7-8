import streamlit as st
import boto3
import tempfile
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_aws import BedrockEmbeddings, ChatBedrock
from langchain_aws import BedrockLLM as Bedrock
from langchain.prompts import PromptTemplate
from langchain_core.prompts import ChatPromptTemplate
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain
import os

from dotenv import load_dotenv

load_dotenv()


# O decorador @st.cache_resource garante que esta função complexa e demorada
# seja executada apenas uma vez, na primeira vez que o app é carregado.
# O objeto 'qa_chain' retornado será reutilizado em todas as interações
# subsequentes do usuário, preservando o estado e a memória da conversa.
@st.cache_resource
def initialize_rag_chain():


    #Conexão com AWS e download do arquivo do S3
    s3 = boto3.client('s3')
    bedrock_runtime = boto3.client(service_name='bedrock-runtime')
    S3_BUCKET = os.environ.get('BUCKET_NAME', 'bucket-de-arquivos')
    KEY_S3 = os.environ.get('KEY_S3', 'teste.pdf')

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        s3.download_fileobj(S3_BUCKET, KEY_S3, tmp_file)
        tmp_file_path = tmp_file.name

    # Carregamento e divisão do documento
    loader = PyPDFLoader(tmp_file_path)
    docs = loader.load()
    
    r_splitter = RecursiveCharacterTextSplitter(
        chunk_size=10000,
        chunk_overlap=100,
        separators=["\n\n", "\n"]
    )
    docs_splitted = r_splitter.split_documents(docs)

    #Criação do Vector Store com Bedrock Embeddings
    # O vector store é criado em memória nessa versão
    vector_store = Chroma.from_documents(
        documents=docs_splitted,
        embedding=BedrockEmbeddings(client=bedrock_runtime),
    )

    # Modelo
    llm = ChatBedrock(
        client=bedrock_runtime,
        model_id="us.deepseek.r1-v1:0", # Usando um modelo mais recente para melhor performance
        model_kwargs={"temperature": 0.1}
    )

    #Criação da memória e do prompt
    memory = ConversationBufferMemory(
        memory_key="chat_history", 
        return_messages=True
    )
    
    system_prompt = (
        "Você é um assistente jurídico especializado. "
        "Use os trechos de contexto a seguir para responder à pergunta. "
        "Se não souber a resposta com base no contexto, diga que não encontrou a informação. "
        "Não invente informações. Seja conciso e direto.\n\n"
        "Contexto:\n{context}"
    )

    # O ChatPromptTemplate combina as mensagens de sistema e do usuário.
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("human", "{question}"),
        ]
    )

    
    qa_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vector_store.as_retriever(search_kwargs={'k': 5}),
        memory=memory,
        combine_docs_chain_kwargs={"prompt": prompt},
        verbose=True
    )
    
    return qa_chain

def get_rag_response(chain, input_text):
    """
    Executa a cadeia com a pergunta do usuário e retorna a resposta.
    """
    response = chain.invoke({"question": input_text})
    return response['answer']