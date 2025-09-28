# 1. Imagem base oficial do Python
FROM python:3.11-slim

# 2. Definir diretório de trabalho dentro do container
WORKDIR /app

# 3. Instalar ferramentas essenciais de build
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    pkg-config \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# 4. Instalar Rust (necessário para pacotes como tiktoken)
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y
ENV PATH="/root/.cargo/bin:${PATH}"

# 5. Copiar os arquivos do projeto para dentro do container
COPY . .

# 6. Instalar as dependências do Python
RUN pip install --no-cache-dir -r requirements.txt

# 7. Expor a porta padrão do Streamlit
EXPOSE 8501

# 8. Comando padrão ao iniciar o container
CMD ["streamlit", "run", "chatbot_frontend.py", "--server.port=8501", "--server.address=0.0.0.0"]

