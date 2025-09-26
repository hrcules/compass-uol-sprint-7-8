FROM python:3.11-slim

# Define diretório de trabalho
WORKDIR /app

# Instala dependências do sistema
# Apenas as que são realmente necessárias, sem o build-essential
RUN apt-get update && apt-get install -y \
    && rm -rf /var/lib/apt/lists/*

# Copia dependências Python
COPY requirements.txt .

# Instala dependências
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código do app
COPY . .

# Usa UTF-8 e garante que os logs apareçam sem buffer
ENV PYTHONUNBUFFERED=1

# Expõe a porta que o Uvicorn vai usar
EXPOSE 8000

# Comando para rodar a aplicação como um servidor web
# "app.main:app" se refere ao arquivo main.py e à variável `app` do FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]