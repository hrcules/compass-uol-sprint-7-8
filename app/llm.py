import boto3
import re
from langchain.prompts import ChatPromptTemplate
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain.chains import create_retrieval_chain
from langchain_aws import BedrockLLM
from .config import AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_SESSION_TOKEN, AWS_REGION
from .vectorstore import criar_vector_store

# Instancia o LLM da AWS Bedrock
print("⚡ Inicializando Bedrock LLM...")
llm = BedrockLLM(
    model_id="us.deepseek.r1-v1:0",
    client=boto3.client(
        service_name="bedrock-runtime",
        region_name=AWS_REGION,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        aws_session_token=AWS_SESSION_TOKEN,
    ),
)
print("✅ LLM inicializado.")

# Cria o vector store e o retriever
print("📦 Criando / carregando Vector Store...")
vector_store = criar_vector_store()
print("✅ Vector Store pronto.")

retriever = vector_store.as_retriever(search_kwargs={"k": 7})
print("🔍 Retriever configurado.")

# Prompt atualizado
prompt = ChatPromptTemplate.from_messages([
    ("system", "Você é um assistente jurídico especializado. Use SOMENTE os documentos fornecidos para responder."),
    ("human", "Documentos:\n{context}\n\nPergunta: {input}\n\nResponda de forma objetiva, citando trechos se possível. Se não encontrar nada, diga: 'Nenhuma informação encontrada nos PDFs.'")
])

print("📝 Prompt configurado.")

# Substitui load_qa_chain
document_chain = create_stuff_documents_chain(
    llm=llm,
    prompt=prompt,
)

# Substitui RetrievalQA
qa_chain = create_retrieval_chain(
    retriever=retriever,
    combine_docs_chain=document_chain,
)

print("🔎 QA chain configurado e pronto para uso.")

# Função para limpar resposta do modelo
def limpar_resposta(texto: str) -> str:
    """
    Remove partes técnicas e tags indesejadas do output do modelo.
    """
    texto = re.sub(r"<think>.*?</think>", "", texto, flags=re.DOTALL | re.IGNORECASE)
    texto = texto.replace("</think>", "")
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


# Função de resposta
def responder_pergunta(pergunta: str) -> str:
    print(f"\n🚀 Nova pergunta recebida: {pergunta}")
    
    # Testar busca no retriever
    try:
        docs = retriever.invoke(pergunta)
        print(f"📂 Documentos recuperados: {len(docs)}")
        for i, d in enumerate(docs[:3], start=1):
            print(f"--- Documento {i} (preview) ---")
            print(d.page_content[:300])  # mostra só começo do texto
            print("-----------------------------")
    except Exception as e:
        print("❌ Erro ao buscar documentos no retriever:", e)
        return "Erro no retriever."

    # Executar QA chain
    try:
        resposta = qa_chain.invoke({"input": pergunta})
        bruto = resposta.get("answer", "")
        print("✅ Resposta bruta da QA Chain:", bruto[:500])  # mostra só os primeiros 500 chars no log
        return limpar_resposta(bruto) or "❌ Nenhuma resposta gerada pelo LLM."
    except Exception as e:
        print("❌ Erro na execução do QA chain:", e)
        return "Erro ao executar QA chain."