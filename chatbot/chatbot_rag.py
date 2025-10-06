import logging
import boto3
import tempfile
import os
import time # Precisamos importar a biblioteca de tempo
from dotenv import load_dotenv

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_aws import BedrockEmbeddings, ChatBedrock
from langchain_core.prompts import ChatPromptTemplate
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationalRetrievalChain

# Carrega as variáveis de ambiente do nosso arquivo .env
load_dotenv()

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# --- Funções para Carregar os Documentos do S3 ---

def load_pdf_from_s3(bucket: str, key: str) -> list:
    """
    Pega um único arquivo PDF lá do S3.
    A gente baixa ele pra um cantinho temporário, processa e depois apaga.
    """
    s3 = boto3.client('s3')
    
    try:
        # Usamos um arquivo temporário pra não deixar lixo na máquina
        with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
            s3.download_fileobj(bucket, key, tmp_file)
            tmp_file_path = tmp_file.name
        
        # Agora o LangChain entra em ação pra carregar o PDF
        loader = PyPDFLoader(tmp_file_path)
        documents = loader.load()
        
        # É uma boa ideia "etiquetar" os documentos com metadados.
        # Assim, a gente sabe de onde veio cada pedaço de informação.
        for doc in documents:
            doc.metadata.update({
                's3_key': key,
                's3_bucket': bucket,
                'arquivo_fonte': os.path.basename(key)
            })
        
        # Limpa o arquivo temporário que usamos
        os.unlink(tmp_file_path)
        logger.info(f"PDF '{key}' carregado com sucesso do S3.")
        
        return documents
        
    except Exception as e:
        logger.error(f" Erro ao carregar o arquivo '{key}' do S3: {str(e)}")
        return []

def load_all_pdfs_from_s3(bucket: str, prefix: str) -> list:
    """
    Varre uma pasta inteira no S3 e carrega todos os PDFs que encontrar.
    'prefix' é o nome da pasta que você quer ler.
    """
    s3 = boto3.client('s3')
    all_documents = []
    
    try:
        # O paginator é importante pra garantir que a gente pegue TODOS os arquivos,
        # mesmo que a pasta tenha milhares deles.
        paginator = s3.get_paginator('list_objects_v2')
        logger.info(f"Buscando arquivos na pasta '{prefix}' do bucket '{bucket}'")
        
        for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
            if 'Contents' not in page:
                continue # Pasta vazia ou algo deu errado, pula pra próxima
                
            for obj in page['Contents']:
                key = obj['Key']
                
                # Vamos processar só o que for PDF de verdade e não for uma pasta
                if key.lower().endswith('.pdf'):
                    logger.info(f"Processando arquivo PDF {key}")
                    documents = load_pdf_from_s3(bucket, key)
                    
                    if documents:
                        all_documents.extend(documents)
                        logger.info(f"Carregadas {len(documents)} páginas de '{key}'.")
                    
                    # Uma pequena pausa pra não sobrecarregar a API da AWS
                    time.sleep(0.1)
        
        logger.info(f"Total de documentos carregados: {len(all_documents)}")
        return all_documents
        
    except Exception as e:
        logger.error(f"Erro ao acessar o S3: {str(e)}")
        return []

# --- Lógica Principal do Chatbot ---

def load_reusable_components():
    """
    Essa é a função que faz o trabalho pesado UMA VEZ SÓ quando o bot inicia.
    Agora, ela chama nossa nova lógica pra carregar todos os PDFs da pasta.
    """
    logger.info("iniciando o Setup principal do chatbot")
    
    # Pega o nome do bucket e da pasta do nosso arquivo .env
    S3_BUCKET = os.getenv('BUCKET_NAME')
    PREFIX_S3 = os.getenv('S3_DATASET_FOLDER') # Mudamos de KEY para PREFIX (pasta)

    if not S3_BUCKET or not PREFIX_S3:
        logger.error("Variaveis de ambiente BUCKET_NAME ou S3_DATASET_FOLDER não encontradas.")
        raise ValueError("Variáveis S3_BUCKET ou PREFIX_S3 não encontradas! Verifique seu arquivo .env")

    # 1. Carrega todos os documentos da pasta especificada no S3
    all_documents = load_all_pdfs_from_s3(bucket=S3_BUCKET, prefix=PREFIX_S3)

    if not all_documents:
        logger.warning("Nenhum documento encontrado. Verifique o bucket e o prefixo no S3.")
        # Se não houver documentos, podemos parar ou continuar com um vector store vazio
        # Por enquanto, vamos parar para evitar erros inesperados.
        raise ValueError("Nenhum documento para processar. Verifique o bucket e o prefixo no S3.")
    
    # 2. Quebra os documentos em pedaços menores (chunks)
    logger.info("Dividindo documentos em chunks...")
    r_splitter = RecursiveCharacterTextSplitter(
        chunk_size=6000, # Reduzido para um valor mais comum e eficiente
        chunk_overlap=500,
        separators=["\n\n", "\n", ". ", ", ", " "]
    )
    docs_splitted = r_splitter.split_documents(all_documents)
    logger.info(f"Documentos divididos em {len(docs_splitted)} chunks (pedaços menores)")

    # 3. Criação do Vector Store com os embeddings
    logger.info("Criando o Vector Store.")
    bedrock_runtime = boto3.client(
        service_name='bedrock-runtime',
        region_name=os.getenv("AWS_REGION")
    )


    # Utilizando o Amazon Titan para os Embeddings e a DeepSeek para Respostas
    embedding_model = BedrockEmbeddings(
    client=bedrock_runtime,
    model_id="amazon.titan-embed-text-v2:0"
    )

    llm = ChatBedrock(
        client=bedrock_runtime,
        model_id="us.deepseek.r1-v1:0",
        model_kwargs={"temperature": 0.1}
    )

    vector_store = Chroma.from_documents(
        documents=docs_splitted,
        embedding=embedding_model,
    )

    # 4. Inicializa o modelo de linguagem (LLM)
    logger.info("Vector Store criado com sucesso.")
    return vector_store, llm

def create_conversational_chain(vector_store, llm):
    """
    Cria a cadeia de conversação para um usuário. É leve e rápida.
    Cada usuário ganha uma dessas, com sua própria memória.
    """
    logger.info("Criando a cadeia de conversação para o usuário.")
    memory = ConversationBufferMemory(
        memory_key="chat_history", 
        return_messages=True
    )
    
    system_prompt = (
        "Você é um assistente jurídico especializado. "
        "Use os trechos de contexto a seguir para responder à pergunta. "
        "Se não souber a resposta com base no contexto, diga que não encontrou a informação. "
        "Entregue apenas a resposta para a pergunta e nada mais, sem os 'Based on the provided context, the answer is:' ou os '<|begin_of_sentence|>'"
        "Não invente informações. Seja conciso e direto.\n\n"
        "Contexto:\n{context}"
    )

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt),
            ("human", "{question}"),
        ]
    )
    
    qa_chain = ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vector_store.as_retriever(search_kwargs={'k': 5}), # Pega os 5 chunks mais relevantes
        memory=memory,
        combine_docs_chain_kwargs={"prompt": prompt},
        verbose=False
    )
    
    logger.info("Cadeia de conversação criada com sucesso.")
    return qa_chain

def get_rag_response(chain, input_text):
    """
    Pega a cadeia de um usuário e a pergunta, e devolve a resposta do bot.
    """
    logger.info(f"Recebendo pergunta do usuário: {input_text}")
    response = chain.invoke({"question": input_text})

    logger.info(f"Resposta do modelo: {response['answer']}")
    return response['answer']