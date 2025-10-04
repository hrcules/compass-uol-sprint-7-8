import boto3
import re
from langchain.prompts import ChatPromptTemplate
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains import create_retrieval_chain
from langchain_aws import BedrockLLM
from .config import AWS_REGION
from .vectorstore import criar_vector_store

print("Inicializando Bedrock LLM...")

bedrock_client = boto3.client(
    service_name="bedrock-runtime",
    region_name=AWS_REGION,
)

llm = BedrockLLM(
    model_id="us.deepseek.r1-v1:0",
    client=bedrock_client,
    model_kwargs={'temperature': 0.2}
)

print("LLM inicializado.")

print("Criando / carregando Vector Store e Retriver...")
vector_store = criar_vector_store()
retriever = vector_store.as_retriever(search_kwargs={"k": 5})
print("Retriever e Vector Store configurados")

prompt = ChatPromptTemplate.from_messages([
    ("system", "Você é um assistente jurídico especializado. Use SOMENTE os documentos fornecidos para responder."),
    ("human", "Documentos:\n{context}\n\nPergunta: {input}\n\nResponda de forma objetiva, citando trechos se possível. Se não encontrar nada, diga: 'Nenhuma informação encontrada nos PDFs.'")
])

print("Prompt configurado.")

document_chain = create_stuff_documents_chain(
    llm=llm,
    prompt=prompt,
)

qa_chain = create_retrieval_chain(
    retriever=retriever,
    combine_docs_chain=document_chain,
)

print("QA chain configurado e pronto para uso.")

def limpar_resposta(texto: str) -> str:
        """
        Remove partes técnicas e tags indesejadas do output do modelo.
        """
        texto = re.sub(r"<think>.*?</think>", "", texto, flags=re.DOTALL | re.IGNORECASE)
        texto = texto.replace("</think>", "")
        texto = re.sub(r"\n{3,}", "\n\n", texto)
        return texto.strip()


def responder_pergunta(pergunta: str) -> str:
    print(f"\nNova pergunta recebida: {pergunta}")

    try:
        resposta = qa_chain.invoke({"input": pergunta})

        print(f"Documentos recuperados: {len(resposta.get('context', []))}")

        return resposta.get("answer", "Não foi possível gerar uma resposta.")

    except Exception as e:
        print(f"❌ Erro na execução da QA chain: {e}")
        return f"Ocorreu um erro ao processar sua pergunta."