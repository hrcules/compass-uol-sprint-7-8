from app.rag import download_pdfs_from_s3, build_vectorstore

if __name__ == "__main__":
    print("Baixando PDFs do S3...")
    download_pdfs_from_s3()

    print("Construindo base vetorial...")
    build_vectorstore()

    print("Base vetorial criada com sucesso!")