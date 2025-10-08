

from langchain_community.vectorstores import Chroma
from langchain.embeddings.base import Embeddings
from config import CHROMA_DIR, TOP_K
from aws_bedrock import embed_texts, generate_text



class BedrockTitanEmbeddings(Embeddings):
    

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
      
        return embed_texts(texts)

    def embed_query(self, text: str) -> list[float]:
        
        return embed_texts([text])[0]



embeddings = BedrockTitanEmbeddings()


vectorstore = Chroma(
    persist_directory=CHROMA_DIR,
    embedding_function=embeddings,
)


def retrieve(query: str) -> list[dict]:
   
    
    results = vectorstore.similarity_search(query, k=TOP_K)

  
    docs = []
    for doc in results:
        docs.append({
            "content": doc.page_content,
            "source": doc.metadata.get("source_file", "desconhecido"),
            "page": doc.metadata.get("page", "?"),
        })

    return docs

def build_prompt(query: str, contexts: list[dict]) -> str:
   
    context_text = ""
    for i, ctx in enumerate(contexts, 1):
        source = ctx["source"]
        page = ctx["page"]
        content = ctx["content"]

        context_text += f"[Documento {i} - {source}, página {page}]\n{content}\n\n"

    if len(context_text) > 3000:
        context_text = context_text[:3000] + "...\n"

    prompt = f"""Você é um assistente jurídico. Leia os documentos abaixo e responda a pergunta.

DOCUMENTOS:
{context_text}

PERGUNTA: {query}

RESPOSTA: Com base nos documentos,"""

    return prompt


def answer(query: str) -> dict:
   
    contexts = retrieve(query)

    if not contexts:
        return {
            "answer": "Não encontrei documentos relevantes para sua pergunta.",
            "sources": [],
        }

    prompt = build_prompt(query, contexts)

    response_text = generate_text(prompt)

    sources = []
    seen = set()
    for ctx in contexts:
        source_key = f"{ctx['source']}::{ctx['page']}"
        if source_key not in seen:
            sources.append(f"{ctx['source']} (pág. {ctx['page']})")
            seen.add(source_key)

    return {
        "answer": response_text,
        "sources": sources,
    }
