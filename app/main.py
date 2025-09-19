from app.rag import carregar_documentos, criar_base_vetorial, carregar_base_vetorial
import os

def main():
    persist_dir = "./chroma_db"

    if not os.path.exists(persist_dir) or len(os.listdir(persist_dir)) == 0:
        print("Nenhuma base encontrada. Carregando documentos e criando embeddings...")
        docs = carregar_documentos("./dataset/juridicos")
        db = criar_base_vetorial(docs, persist_directory=persist_dir)
        print("Base criada com sucesso!")
    else:
        print("Base já existente. Carregando...")
        db = carregar_base_vetorial(persist_directory=persist_dir)
        print("Base carregada com sucesso!")

if __name__ == "__main__":
    main()