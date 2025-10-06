# PROJETO 4 - SPRINT 7 e 8 | INTELIGÊNCIA ARTIFICIAL

## 🧠 SOBRE O PROJETO

Este projeto foi desenvolvido como parte da **Sprint 7 e 8** do programa de **formação em Inteligência Artificial**, promovido pela **Compass UOL** em parceria com a **AWS**.

O objetivo foi criar um **chatbot para consulta de documentos jurídicos** utilizando a técnica de **RAG (Retrieval Augmented Generation)** com o **Amazon Bedrock**.

Os documentos jurídicos foram armazenados em um **bucket S3** e processados com **LangChain + Chroma** para criação de embeddings. O mecanismo de perguntas e respostas é exposto via **Telegram**, com backend rodando em **EC2** e monitoramento de logs no **CloudWatch**.
***

## 📁 ESTRUTURA DE PASTAS

```basht
📁 sprints-7-8-junho/
├── 📁app/                         # Código-fonte principal do chatbot
│   ├── bucket_s3.py                # Funções para integração com S3
│   ├── cloudwatch.py               # Funções para enviar logs ao CloudWatch
│   ├── config.py                   # Configurações e variáveis do projeto
│   ├── llm.py                      # Conexão e uso do Amazon Bedrock (LLM)
│   ├── main.py                     # Arquivo principal para execução do bot
│   └── vectorstore.py              # Criação e consulta de embeddings (ChromaDB)
│
├── 📁assets/                       # Diagramas e imagens do projeto
│   └── sprints_7-8.jpg             # Arquitetura do sistema
│
├── 📁dataset/                      # Base de dados utilizada no RAG
│   └── 📁juridicos/                # Documentos jurídicos de exemplo
│   │
│   └── juridicos.zip
│
├── 📁scripts/                      # Scripts auxiliares
│   └── ingest.py                   # Script para ingestão de documentos no pipeline RAG
│
├── .dockerignore                   # Arquivos ignorados pelo Docker
├── .gitignore                      # Arquivos ignorados pelo Git
├── docker-compose.yml              # Orquestração com Docker Compose
├── Dockerfile                      # Configuração da imagem Docker
├── README.md                       # Documentação do projeto
└── requirements.txt                # Dependências do projeto
```

***

## ⚙️ FUNCIONALIDADES IMPLEMENTADAS

- 📥 Upload e armazenamento dos documentos no **Amazon S3**
- 🧠 Criação de **embeddings com Bedrock**
- 📂 Indexação e consultas semânticas com **ChromaDB**
- 🤖 Implementação do pipeline **RAG com LangChain**
- 💬 Interface do usuário via **Telegram Bot**
- 🖥️ Execução do backend em **EC2** com suporte a `Docker/Docker Compose`
- 📊 Registro e monitoramento de eventos no **CloudWatch**

***

## 🛠️ TECNOLOGIAS UTILIZADAS

- `Python 3.10`
- `Amazon EC2`
- `Amazon S3`
- `Amazon Bedrock`
- `LangChain`
- `ChromaDB`
- `Telegram Bot API`
- `AWS CloudWatch`
- `Docker`
- `Docker Compose`
- `Git/GitHub`

***

## 🧪 DETALHES DO DESENVOLVIMENTO

- Os documentos jurídicos foram carregados no **S3** e processados com **LangChain** usando o ``PyPDFLoader``.
- O **Amazon Bedrock** foi utilizado para criar embeddings e respostas contextuais.
- O armazenamento vetorial e buscas foram realizados com **ChromaDB**.
- O backend foi containerizado com **Docker** e pode ser orquestrado via **Docker Compose**.
- O **Telegram Bot** permite interação direta com o usuário final.
- Os logs de processamento e erros são enviados para o **CloudWatch**.

***

## 🚧 DIFICULDADES ENCONTRADAS

- ⚠️ Configuração do **Docker Compose** para rodar em **EC2**
- ⚠️ Integração correta do **LangChain com Chroma** para recuperação de documentos relevantes
- ⚠️ Permissões do **IAM** para acesso ao **Bedrock**, **S3** e **CloudWatch**
- ⚠️ Ajustes no **Token do Telegram Bot** para autenticação com **API Gateway**
- ⚠️ Escalabilidade do **EC2** frente a múltiplos usuários simultâneos

***

## 🚀 DEPLOY NA AWS

1. **Subir os documentos no S3**

2. **Rodar ingestão para gerar embeddings:**

```bash
python scripts/ingest.py
```

3. **Executar a aplicação na instância EC2:**

```bash
python main.py
```

4. **Configurar permissiões no IAM:**

- AmazonS3FullAccess
- AmazonTextractFullAccess
- CloudWatchLogsFullAccess

***

## 🤖 Ativação do Webhook no Telegram

Por padrão, o Telegram não sabe onde está hospedado o seu bot. O comando abaixo serve para fazer a ligação final entre o bot no Telegram e a aplicação que está rodando na AWS:

```bash
curl -X POST https://api.telegram.org/bot8291730152:AAEmF1_VSJlFpa9qa0DE4uGPXoExpgnb17E/setWebhook -H "Content-Type: application/json" -d '{"url": "https://vkfkdxv8wb.execute-api.us-east-1.amazonaws.com/webhook"}'
```

**🔎 Como funciona?**

- Antes de rodar o comando, o Telegram recebe as mensagens, mas não sabe para onde enviá-las, por isso o bot não responde.
- Quando rodamos o curl, estamos dizendo ao Telegram:

“Telegram, toda mensagem que chegar para esse bot, envie para este link (o webhook).”

- A partir desse momento:
   1. O Telegram encaminha todas as mensagens para o endpoint configurado na AWS.
   2. O servidor processa a requisição e responde em tempo real.

✅ Em resumo: **esse comando ativa o webhook e faz o bot funcionar em produção.**

***

## 🖥️ COMO UTILIZAR O SISTEMA

1. **Clone o repositório:**

  ```bash
   git clone https://github.com/Compass-pb-aws-2025-JUNHO/sprints-7-8-junho.git
   ```

2. **Acesse a pasta do projeto:**

  ```bash
   cd sprints-7-8-junho
   ```

3. **Troque para a branch do Squad 4:**

  ```bash
   git checkout squad-4
   ```

4. **Instale as dependências:**

  ```bash
   pip install -r requirements.txt
   ```

5. **Configure as variáveis no `.env`:**

  ```bash
   AWS_ACCESS_KEY_ID=sua_chave
   AWS_SECRET_ACCESS_KEY=sua_chave_secreta
   AWS_SESSION_TOKEN=sessao_token
   AWS_REGION=us-east-1
   TELEGRAM_BOT_TOKEN=seu_token
   AWS_DEFAULT_REGION=us-east-1
   ```

6. **Inicie o chatbot:**

```bash
    python main.py
   ```

***

## 🌐 Acesso ao Chatbot

Para interagir com o chatbot, acesse o link público do bot no Telegram:

Link: http://t.me/rag_judicial_bot

***

## 📌 STATUS DO PROJETO
![Badge Concluído](http://img.shields.io/static/v1?label=STATUS&message=CONCLUÍDO&color=brightgreen&style=for-the-badge)

***

## 👥 AUTORES - SQUAD 4

- [Iago Ferreira Silva](https://github.com/Iago-Ferreira-Silva)  
- [Iara Rodrigues Beserra](https://github.com/iarabeserra)  
- [Vitória Iani Macedo Braga](https://github.com/viani234)  
- [José Guilherme Lino De Sá](https://github.com/GuilhermeLino3005)  
- [Carlos Eduardo Amaro De Sousa Franco De Sá](https://github.com/k4duzer4)