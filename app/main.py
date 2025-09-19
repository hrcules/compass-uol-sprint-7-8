import os
from app.rag import carregar_documentos, criar_base_vectores, CHROMA_PATH
from app.telegram_bot import run_bot

if __name__ == "__main__":
    # Se não existir uma base Chroma, cria
    if not os.path.exists(CHROMA_PATH) or not os.listdir(CHROMA_PATH):
        print("🔄 Criando base vetorial...")
        docs = carregar_documentos("./app/dataset")
        criar_base_vectores(docs)
    else:
        print("✅ Base Chroma já existente. Pulando criação.")

    # Inicia o bot no Telegram
    run_bot()