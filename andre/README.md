# Projeto 04 (Sprint 7 e 8) - Squad 2

Chatbot para consulta de documentos jurídicos usando RAG (Retrieval Augmented Generation).

## Como utilizar

Acesse o bot no Telegram: [ConsultorCompassBot](https://t.me/ConsultorCompassBot)

## Funcionalidades

- **Consulta Jurídica em PDF:** Responde perguntas com base em um documento jurídico, fornecendo respostas detalhadas e fundamentadas.  
- **Integração com AWS S3:** Carrega automaticamente PDFs de um bucket S3.  
- **Processamento e Divisão de Texto:** Divide documentos grandes em blocos para buscas mais precisas.  
- **Vetorização com Bedrock:** Gera embeddings semânticos para recuperar informações relevantes.  
- **Armazenamento e Busca com Chroma:** Permite consultas rápidas e precisas por similaridade.  
- **Geração de Respostas com LLM:** Produz respostas claras, completas e com referência ao contexto.  
- **Função de Consulta Simplificada:** Permite chamar o chatbot com uma única função `fazer_consulta_juridica(pergunta)`.

## Stack utilizada

**Linguagem e Framework**  
- Python – Linguagem principal do projeto.  
- LangChain – Framework para criar cadeias de processamento de texto e integração com LLMs.  

**Armazenamento e Computação**  
- Amazon S3 (boto3) – Armazenamento e leitura de PDFs diretamente da nuvem AWS.  
- Chroma – Base de dados vetorial para armazenar embeddings e realizar buscas semânticas rápidas.  

**Modelos de Linguagem e Embeddings**  
- Amazon Bedrock LLM (BedrockLLM) – Geração de respostas em linguagem natural com modelos de IA.  
- Amazon Bedrock Embeddings (BedrockEmbeddings) – Criação de embeddings semânticos para documentos jurídicos.  

**Processamento de Documentos**  
- PyPDFLoader – Carregamento de PDFs.  
- RecursiveCharacterTextSplitter – Divisão do texto em blocos menores para melhor recuperação de informação.  

## Autores

- [@André Vasconcelos](https://github.com/AndreVasconcel)
