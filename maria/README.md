# 🤖 Juridico RAG Bot

Chatbot jurídico com RAG (Retrieval-Augmented Generation) usando Amazon Bedrock e Telegram.

## 📋 O que faz

Este bot responde perguntas jurídicas baseadas em documentos PDF armazenados no S3:

1. **Baixa PDFs** do bucket S3 `meu-bucket-juridico/dataset/`
2. **Quebra em chunks** e cria embeddings usando Amazon Titan
3. **Indexa no ChromaDB** (persistência local)
4. **Recebe perguntas** via Telegram
5. **Busca documentos** relevantes no Chroma
6. **Gera respostas** usando Amazon Bedrock (Titan Text)
7. **Cita fontes** (arquivo e página)

## 🔧 Pré-requisitos

### EC2 Ubuntu 22.04 com IAM Role

A instância EC2 precisa ter uma IAM Role com estas permissões:

- **AmazonS3ReadOnlyAccess** (para baixar PDFs do S3)
- **AmazonBedrockFullAccess** (para usar Titan embeddings e text)
- **CloudWatchLogsFullAccess** (para enviar logs)

### Modelos Bedrock

- **Embeddings:** `amazon.titan-embed-text-v2:0`
- **Geração de texto:** `amazon.titan-text-premier-v1:0`

Certifique-se de que esses modelos estão habilitados na região `us-east-1` (ou a região que você configurar).

## 🚀 Instalação

### 1. Clone ou copie o projeto

```bash
cd ~
# (copie a pasta juridico-rag-bot para a EC2)
cd juridico-rag-bot
```

### 2. Instale o Python 3.11

```bash
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3-pip
```

### 3. Crie um ambiente virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Instale as dependências

```bash
pip install -U pip
pip install -r requirements.txt
```

### 5. Configure o arquivo .env

```bash
cp .env.example .env
nano .env
```

**Preencha obrigatoriamente:**

```env
TELEGRAM_BOT_TOKEN=seu_token_aqui
```

Para obter o token:
1. Fale com [@BotFather](https://t.me/BotFather) no Telegram
2. Use o comando `/newbot`
3. Copie o token gerado

**Opcional:** ajuste outras variáveis se necessário (região, bucket, modelos).

## 📥 Ingestão de dados

### Baixar PDFs do S3 e indexar

```bash
python ingest.py --from-s3
```

### Apenas indexar PDFs locais (em ./dataset/)

```bash
python ingest.py
```

### Reindexar (apaga índice e recria)

```bash
python ingest.py --reindex
```

## ▶️ Rodar o bot

```bash
python app.py
```

O bot vai:
- Conectar ao Telegram
- Aguardar mensagens
- Responder perguntas usando RAG

Deixe rodando em segundo plano (use `screen`, `tmux` ou `nohup`):

```bash
nohup python app.py > bot.log 2>&1 &
```

## 💬 Usando o bot

No Telegram, fale com seu bot:

**Comandos:**
- `/start` - Mensagem de boas-vindas
- `/help` - Como usar
- `/reindex` - Reindexar documentos (admin)

**Perguntas:**
Basta enviar uma mensagem de texto normal:

```
Qual o prazo do artigo 5º da lei X?
```

O bot vai:
1. Buscar nos documentos indexados
2. Gerar uma resposta baseada nos trechos encontrados
3. Citar as fontes (arquivo e página)

## 📂 Estrutura do projeto

```
juridico-rag-bot/
├── app.py              # Bot do Telegram (long polling)
├── rag.py              # Sistema RAG (retrieve + generate)
├── ingest.py           # Download do S3 + indexação
├── aws_bedrock.py      # Chamadas ao Bedrock (Titan)
├── config.py           # Configurações (.env)
├── requirements.txt    # Dependências Python
├── .env.example        # Exemplo de configuração
├── .env                # Configuração real (não commitado)
├── README.md           # Este arquivo
├── .gitignore          # Arquivos ignorados pelo Git
├── dataset/            # PDFs baixados do S3
└── .chroma/            # Índice do ChromaDB (persistente)
```

## 🧪 Teste

Exemplo de pergunta (depende dos PDFs no bucket):

```
Qual o prazo do artigo 5º?
```

Resposta esperada:
```
Resposta:
Segundo o documento lei_exemplo.pdf, página 3, o prazo do artigo 5º é de 30 dias.

📑 Fontes:
• lei_exemplo.pdf (pág. 3)
```

## 🐛 Troubleshooting

### Erro: "TELEGRAM_BOT_TOKEN não configurado"

- Verifique se você copiou `.env.example` para `.env`
- Preencha o token do bot no arquivo `.env`

### Erro: "AccessDenied" ao baixar do S3

- Verifique se a IAM Role da EC2 tem permissão `s3:GetObject`
- Confirme o nome do bucket e prefixo no `.env`

### Erro: "ValidationException" do Bedrock

- Verifique se os modelos estão habilitados na região configurada
- Acesse o console do Bedrock → Model access → Request access

### Bot não responde perguntas

- Verifique se o índice foi criado: `ls -la .chroma/`
- Rode `python ingest.py` novamente
- Verifique os logs: `tail -f bot.log`

### PDFs sem texto (OCR)

- O PyPDF só lê texto de PDFs "normais"
- Se o PDF for escaneado (imagem), precisa de OCR antes
- Use ferramentas como Tesseract ou Textract

### Mensagem muito grande no Telegram

- O bot divide automaticamente mensagens > 4000 caracteres
- Se ainda houver problemas, ajuste o `MAX_CHUNK_SIZE` no `.env`

### CloudWatch Logs não funciona

- Verifique se a IAM Role tem permissão `logs:PutLogEvents`
- Se não tiver permissão, o bot continua funcionando (usa stdout)

## 📝 Logs

Os logs são enviados para o CloudWatch Logs (grupo `/juridico-rag-bot`) se a permissão estiver configurada.

Para ver logs locais:

```bash
tail -f bot.log
```

## 🔒 Segurança

- **Nunca commite** o arquivo `.env` (ele contém o token do bot)
- **Restrinja** o comando `/reindex` em produção (pode ser removido)
- **Use** IAM Roles, não credenciais hardcoded

## 📦 Dependências principais

- `langchain` - Framework para RAG
- `chromadb` - Banco vetorial
- `pypdf` - Leitura de PDFs
- `python-telegram-bot` - API do Telegram
- `boto3` - SDK da AWS
- `watchtower` - CloudWatch Logs

## 🤝 Contribuindo

Este é um projeto simples e direto, pensado para devs júnior. Código limpo e comentado.

## 📄 Licença

Livre para uso pessoal e comercial.
