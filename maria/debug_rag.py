

import rag

print("=" * 60)
print("TESTE 1: Buscar documentos sobre 'embargos'")
print("=" * 60)

query = "Quais sao as decisoes sobre embargos?"
docs = rag.retrieve(query)

print(f"\nEncontrados {len(docs)} documentos:\n")
for i, doc in enumerate(docs, 1):
    print(f"[{i}] {doc['source']} - pagina {doc['page']}")
    print(f"    Conteudo: {doc['content'][:200]}...\n")

print("\n" + "=" * 60)
print("TESTE 2: Resposta completa do RAG")
print("=" * 60)

result = rag.answer(query)
print(f"\nResposta:\n{result['answer']}\n")
print(f"Fontes: {result['sources']}")

print("\n" + "=" * 60)
print("TESTE 3: Prompt enviado ao Bedrock")
print("=" * 60)

prompt = rag.build_prompt(query, docs)
print(f"\n{prompt}\n")
