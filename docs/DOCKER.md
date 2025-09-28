# Chatbot Jurídico – Projeto Dockerizado

## 1. Pré-requisitos 

Antes de começar, você precisa ter o docker instalado na sua máquina:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)  
- [Git](https://git-scm.com/) (para clonar o repositório)

Todas as dependências do projeto serão instaladas automaticamente **dentro do container Docker** durante a criação da imagem.

## 2. Como rodar o projeto localmente com Docker

Siga os passos abaixo para rodar o chatbot localmente:

### 1. Clone o repositório e abra a pasta em que o repositório foi clonado

-> git clone https://github.com/seu-usuario/chatbot-juridico.git
-> cd chatbot-juridico

### 2. Crie a imagem Docker

Dentro da pasta do projeto, execute no terminal:

-> docker build -t meu_chatbot .

### 3. Rode o container

Depois que a imagem for criada, execute no terminal:

 -> docker run -p 8501:8501 meu_chatbot

### 4. Acesse no navegador

Abra o navegador e acesse:

http://localhost:8501 (Interface gerada com Streamlit)

### Observações: 

Atualmente, o projeto está totalmente funcional em ambiente local.
Para implantação em produção, será necessário:

-> Configurar credenciais da AWS via variáveis de ambiente.
-> Ajustar o Dockerfile para incluir essas variáveis na instância EC2.
-> Implementar o container na EC2.

Esses ajustes serão feitos posteriormente à configuração definitiva das credenciais de acesso.