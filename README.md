# 🤖 Bot Consultor Jurídico - RAG com AWS

## 📋 Sobre

Este projeto foi desenvolvido como parte das Sprints 7 e 8 do programa de formação em Inteligência Artificial, promovido pela Compass UOL com a AWS.

O objetivo foi criar um bot inteligente para consultas jurídicas utilizando técnicas de **Retrieval-Augmented Generation (RAG)**, integrando múltiplos serviços AWS para oferecer respostas precisas baseadas em documentos jurídicos reais.

O sistema combina o poder do **AWS Bedrock** (LLM Titan) com **ChromaDB** para busca vetorial, permitindo que usuários façam perguntas em linguagem natural via **Telegram** e recebam respostas contextualizadas extraídas de uma base de conhecimento jurídico armazenada no **S3**.

Todos os logs e interações são monitorados em tempo real através do **CloudWatch**, garantindo observabilidade completa da aplicação containerizada com **Docker**.

---

## 🚀 Funcionalidades

- **Consultas Jurídicas Inteligentes**: Responde perguntas baseadas em documentos PDF
- **Sistema RAG**: Combina busca vetorial (ChromaDB) + LLM (AWS Bedrock)
- **Interface Telegram**: Conversa natural via bot do Telegram
- **Armazenamento S3**: Documentos jurídicos hospedados na AWS
- **Logs CloudWatch**: Monitoramento centralizado na AWS
- **Docker**: Deploy containerizado para facilitar implantação

## 🏗️ Arquitetura

```
Telegram Bot ↔ RAG System ↔ AWS Bedrock (LLM)
                    ↕
               ChromaDB (Vetores)
                    ↕
                AWS S3 (PDFs)
                    ↕
            AWS CloudWatch (Logs)
```

## 📋 Pré-requisitos

### AWS
- Conta AWS ativa
- Bucket S3 com documentos PDF na **raiz**
- IAM Role com permissões:
  - `AmazonS3FullAccess`
  - `AmazonBedrockFullAccess`
  - `AmazonCloudWatchFullAccess`

### Telegram
- Bot Token do @BotFather

### Infraestrutura
- EC2 (t2.small ou superior)
- Docker instalado

## 🐳 Deploy com Docker

### 1. Preparar Ambiente AWS

**Criar IAM Role:**
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "s3:GetObject",
                "s3:ListBucket",
                "bedrock:InvokeModel",
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents"
            ],
            "Resource": "*"
        }
    ]
}
```

### 2. Configurar EC2

**Instalar Docker:**
```bash
sudo yum update -y
sudo yum install docker -y
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -a -G docker ec2-user
```
⚠️ **Fazer logout/login após este comando**

### 3. Executar Bot

**Comando completo:**
```bash
docker run -d --name bot \
  --log-driver=awslogs \
  --log-opt awslogs-group=/aws/chatbot-juridico \
  --log-opt awslogs-region=us-east-1 \
  --log-opt awslogs-create-group=true \
  -e BOT_TOKEN="SEU_TOKEN_AQUI" \
  -e S3_BUCKET_NAME="SEU_BUCKET_AQUI" \
  -e AWS_REGION="us-east-1" \
  --restart unless-stopped \
  claudi0jr/juridico-bot:bot
```

## 💻 Desenvolvimento Local

**Para testar localmente:**

```bash
# 1. Clonar repositório (branch squad-3)
git clone -b squad-3 https://github.com/Compass-pb-aws-2025-JUNHO/sprints-7-8-junho.git
cd sprints-7-8-junho
```

**2. Configurar .env com suas credenciais:**
```env
BOT_TOKEN=seu_token_bot
S3_BUCKET_NAME=seu_bucket_s3
AWS_ACCESS_KEY_ID=sua_access_key
AWS_SECRET_ACCESS_KEY=sua_secret_key
AWS_REGION=us-east-1
```

**3. Executar:**
```bash
# Instalar dependências
pip install -r requirements.txt

# Executar bot
python telegram/telegram_bot.py
```

## 📱 Como Usar

**🤖 Acesse o bot:** [https://t.me/ConsultaJuridicaBot](https://t.me/ConsultaJuridicaBot)

1. **Iniciar conversa**: Mande "oi" ou "olá"
2. **Fazer perguntas**: Digite diretamente suas perguntas

## 📝 Sugestões de Busca

**Perguntas Gerais:**
- "Qual o prazo para recurso extraordinário?"
- "Quais são os requisitos para embargos?"
- "Explique sobre repercussão geral no STF"
- "A discussão sobre o marco inicial da prescrição da pretensão executória, presente no recurso de Edvanaldo Guimarães Pereira, é objeto de repercussão geral no STF?"
- "Qual o número do processo referente aos Embargos de Declaração Cível que tem como relatora a Desa. Iolanda Santos Guimarães?"
- "Quem é a relatora do processo 20223614?"
- "Quem são as partes no processo RE 1461810?"
- "Qual tribunal julgou o processo 20223614?"
- "Qual o número do agravo no processo ARE 1467493?"
- "Quem foi o relator do recurso extraordinário 1463299?"
- "Qual desembargador relatou o acórdão recorrido no ARE 1467492?"
- "Quando foi julgado o processo ARE 1467492?"
- "Qual a diferença entre os casos ARE 1467492 e ARE 1467493?"
- "Compare as decisões dos processos RE 1461810 e RE 1463299"

## Comandos para devs.
   - `/listar` - Ver arquivos no S3
   - `/status` - Status da conexão S3

## 📁 Estrutura do Projeto

```
├── telegram/
│   └── telegram_bot.py          # Bot principal
├── src/
│   ├── rag/
│   │   └── llm_rag_config.py    # Sistema RAG + LLM
│   └── aws/
│       ├── config_s3.py         # Cliente S3
│       └── cloudwatch.py        # Logs CloudWatch
├── dataset/
│   ├── ARE1467492/              # Documentos jurídicos
│   ├── ARE1467493/              # (organizados por caso)
│   ├── RE1461810/
│   └── RE1463299/
├── assets/                      # Recursos do projeto
├── Dockerfile                   # Imagem Docker
├── docker-compose.yml          # Orquestração
└── requirements.txt            # Dependências Python
```

## 🔧 Tecnologias

- **Python 3.11**: Linguagem principal
- **LangChain**: Framework RAG
- **ChromaDB**: Banco vetorial
- **AWS Bedrock**: LLM (Titan Text Express)
- **AWS S3**: Armazenamento documentos
- **AWS CloudWatch**: Logs e monitoramento
- **Docker**: Containerização
- **Telegram Bot API**: Interface usuário

## 🚨 Importante

- **PDFs devem estar na RAIZ do bucket S3**
- **IAM Role deve estar anexada à EC2**
- **Bot reinicia automaticamente** quando EC2 é religada
- **Aguardar ~1 minuto** para inicialização completa

---

## 👥 AUTORES - SQUAD 3

  - [Cláudio Crispim Campos Júnior](https://github.com/claudi0jr)
  - [Hercules da Costa Silva Filho](https://github.com/hrcules)
  - [Lucas Marcelino Lima Gomes](https://github.com/lucasmlg1)
  - [Paulo Jose Ribeiro Souza](https://github.com/paulobsouza)





