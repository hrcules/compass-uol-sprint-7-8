# Projeto 4 (Sprint 7 e 8)

Avaliação das sétima e oitava sprints do programa de bolsas Compass UOL para formação em Inteligência Artificial para AWS.

## Visão Geral - Juridinho 🤓

**Juridinho** é um assistente de conversação inteligente projetado para o domínio jurídico. Ele utiliza a técnica de Geração Aumentada por Recuperação (RAG) para responder a perguntas com base em uma coleção de documentos privados (PDFs) armazenados de forma segura no **AWS S3**.

O chatbot é alimentado por modelos de linguagem de ponta da **AWS Bedrock** e é acessível por meio de uma interface intuitiva no **Telegram**, permitindo que múltiplos usuários interajam com ele simultaneamente, cada um com sua própria memória de conversa.

## 👥 Autores (Squad 5)
**João Matheus Alves Costa**

**Julio Cesar Morais Satyro**

**Ítalo Dias Dos Santos**

**Cauê Marques Martins Santos**

---
## Funcionalidades

- **Busca Inteligente em Documentos:** Responde perguntas baseadas no conteúdo de múltiplos arquivos PDF.

- **Integração com AWS:** Utiliza o S3 para armazenamento de documentos e o Bedrock para LLMs e Embeddings, garantindo escalabilidade e segurança.

- **Memória Conversacional:** Mantém o contexto da conversa para cada usuário individualmente.

- **Interface Acessível:** Interação fácil e direta através de um bot no Telegram.
---
## Tecnologias Utilizadas
 
### Linguagem de Programação
 
- **Python 3.x:** Linguagem principal utilizada para desenvolvimento e configurações do chatbot e da exposição dele no Telegram.
 
### Serviços AWS
 
- **Amazon Bedrock:** Catálogo de modelos de IA pré-treinados.
- **AWS EC2:** Máquina operando na nuvem, fazendo o trabalho de rodar o chatbot e comunicar com o Telegram.
- **Amazon S3:** Armazenamento de arquivos e organização do dataset.
- **Amazon CloudWatch:** Monitoramento e logging das execuções e respostas do chatbot.
 
### Frameworks e Bibliotecas
 
- **LangChain:** Orquestração de funcionamento do chatbot, trazendo todas as bibliotecas necessárias desde a leitura dos PDFs e embedding, até a integração com o Bedrock para montar a resposta.
- **ChromaDB:** Banco de dados vetorial feito usando um modelo de embedding.
- **Boto3:** SDK da AWS para integração com serviços AWS
- **Telegram:** Uso do BotFather para obter o bot e o seu Token, junto com as libs do Telegram para comunicar o chatbot com ele.
 
### Modelos de IA (Bedrock)
 
- **us.deepseek.r1-v1:0:** O Deepseek R1 é usado para a geração da resposta pro usuário a partir do contexto puxado da base de dados vetorial.
- **amazon.titan-embed-text-v2:0:** Modelo de embedding entregado para montar a base de dados vetorial pelo ChromaDB. 
 

---
## 📂Estrutura de pastas

```
📂 projeto
├── 📂 assets
├── 📂 chatbot
│   ├── chatbot_rag.py # Funcionamento do chatbot
│   ├── telegram_bot.py # Exposição no Telegram
├── 📂 dataset # Documentos ingeridos pelo bot
├── 📂 docs
│   ├── DOCKER.md # Tutorial detalhado de Deploy usando Docker e EC2
├── .gitignore
├── Dockerfile
├── README.md
├── requirements.txt # Requisitos de bibliotecas

```
---

# Como testar?

## Interação com o bot
Você pode interagir com o bot acessando pelo **Telegram** o  link **[@squad5_juribot](https://t.me/squad5_juribot)**, e fazer perguntas sobre os documentos do dataset, caso você não queira ler os documentos para saber quais perguntas fazer, separamos alguns exemplos para teste bem [Aqui](docs/PERGUNTAS.md).

## Testes Avançados e Deploy na AWS

### Requisitos
Antes de ir fazer seus testes e Deploy, é importante ter:

- Uma conta na AWS com credenciais configuradas no CLI
- Seu bot e credenciais criados no [BotFather](https://t.me/BotFather)
- Permissões concedidas no Bedrock para acessar o **deepseek.r1-v1:0** e o **amazon.titan-embed-text-v2:0**
- O dataset upado dentro de uma pasta em um bucket no S3 (**EXTRAIDO FORA DO ZIP**)
- Docker Instalado

Após ter todos os requisitos, você pode seguir os passos no
[Tutorial](docs/DOCKER.md) avançado de testes e deploy.

---
## Dificuldades Encontradas

- Dificuldades para encontrar um bom ponto de equilíbrio para o chunk size e o chunk overlap
- Em algumas máquinas, havia dificuldade na execução local do projeto, até especificarmos o modelo de embedding.

## Processo de desenvolvimento

Nas primeiras semanas foram feitos vários testes com exemplos dos cursos de Bedrock que assistimos, a fundação desse projeto é feito no chatbot feito na seção 7 do primeiro curso da sprint 7, depois foi implementada a ingestão de um único documento no bot, e assim foi feito o primeiro commit do repositório.

Continuamos evoluindo ao implementar a exposição do bot ao telegram, e ao fazer ele ingerir todo o dataset, depois disso, realizamos algumas configurações no docker para fazer o deploy na AWS, enquanto faziamos testes da qualidade das respostas, e ajustando as configurações de embedding e das divisões dos chunks dos documentos, até acharmos um bom ponto de equilíbrio.

Após isso, apenas consertamos alguns bugs e refinamos o acompanhamento dos logs pelo CloudWatch e fizemos a documentação do projeto.
