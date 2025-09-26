import os
import tempfile
from langchain_community.document_loaders import PyPDFLoader
from .config import s3, meu_bucket, prefix

def carregar_documentos():
    response = s3.list_objects_v2(Bucket=meu_bucket, Prefix=prefix)
    documents = []

    pasta_tmp = tempfile.gettempdir()
    objetos = response.get("Contents", [])
    print(f"📦 Arquivos encontrados no S3: {[obj['Key'] for obj in objetos]}")

    for objeto in objetos:
        key = objeto["Key"]

        if key.endswith(".pdf"):
            local_path = os.path.join(pasta_tmp, os.path.basename(key))
            print(f"⬇️ Baixando {key} para {local_path}")
            s3.download_file(meu_bucket, key, local_path)

            loader = PyPDFLoader(local_path)
            loaded = loader.load()
            print(f"📄 {key} → {len(loaded)} páginas carregadas")
            documents.extend(loaded)

    print(f"✅ Total de documentos carregados: {len(documents)}")
    return documents