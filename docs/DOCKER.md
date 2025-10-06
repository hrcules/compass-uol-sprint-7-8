# Chatbot Jurídico – Projeto Dockerizado

Este projeto é um chatbot jurídico que consome documentos do S3, gera embeddings com Amazon Bedrock e responde via Telegram. Ele pode ser executado localmente com Docker ou implantado em produção via EC2.

---

## 1. Pré-requisitos  

Antes de começar, você precisa ter o **Docker** instalado na sua máquina:

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)  
- [Git](https://git-scm.com/) (para clonar o repositório)

Todas as dependências do projeto serão instaladas automaticamente **dentro do container Docker** durante a criação da imagem.

---

## 2. Como rodar o projeto localmente com Docker (Opcional – teste)

Siga os passos abaixo para rodar o chatbot **localmente**:

### 1. Clone o repositório e abra a pasta do projeto

```bash
git clone https://github.com/seu-usuario/chatbot-juridico.git
cd chatbot-juridico
```

### 2. Crie a imagem Docker

```bash
docker build -t nome-da-imagem .
```

> `nome-da-imagem` → Substitua pelo nome que deseja dar à imagem.  
> O ponto final (`.`) indica que o Dockerfile está na pasta atual.

### 3. Rode o container localmente

```bash
docker run -d --name chatbot_juridico nome-da-imagem
```

Explicando:

- `-d` → Executa em segundo plano  
- `--name chatbot_juridico` → Dá um nome ao container  
- `nome-da-imagem` → Nome da imagem criada anteriormente

---

##  3. Implantação em produção (AWS EC2)

### 1. Conecte-se à sua instância via SSH

```bash
ssh -i "sua-chave.pem" ec2-user@seu-endereco-publico
```

### 2. Instale o Docker na EC2

```bash
sudo yum update -y
sudo yum install docker -y
sudo service docker start
sudo usermod -aG docker ec2-user
```

Explicando:

- `sudo yum update -y` → Atualiza todos os pacotes do sistema  
- `sudo yum install docker -y` → Instala o Docker  
- `sudo service docker start` → Inicia o serviço do Docker  
- `sudo usermod -aG docker ec2-user` → Adiciona o usuário ao grupo Docker (opcional, serve para usar Docker sem **sudo**)

---

### 3. Clone o repositório dentro da EC2 e abra a pasta

```bash
git clone https://github.com/seu-usuario/chatbot-juridico.git
cd chatbot-juridico
```

---

### 4. Crie o arquivo `.env` com suas credenciais

Crie um arquivo chamado `.env` na raiz do projeto com o seguinte conteúdo:

```env
TELEGRAM_TOKEN=seu_token_do_bot

S3_BUCKET_NAME=squad5-chatbot
S3_PREFIX=dataset # Pasta onde está localizado o dataset dentro do bucket
AWS_REGION=us-east-1

AWS_ACCESS_KEY_ID=SEU_ACCESS_KEY
AWS_SECRET_ACCESS_KEY=SEU_SECRET_KEY
AWS_SESSION_TOKEN=SEU_SESSION_TOKEN  (somente se for temporário)

```
> Essas credenciais devem ter acesso ao S3 e aos modelos Titan e DeepSeek no Amazon Bedrock.

---

### 5. Crie a imagem Docker na EC2

Se você ainda não criou a imagem na EC2, execute:

```bash
docker build -t nome_imagem .
```

---

### 6. Rode o container em produção


```bash
docker run -d --env-file .env --name chatbot_juridico nome_imagem
```

#### Usando a imagem publicada no Docker Hub:

```bash
sudo docker run -d \
  --env-file .env \
  --name chatbot_juridico \
  usuario-docker/nome_imagem:latest
```
> Substitua **usuario-docker** pelo nome do seu usuário docker
> Substitua **nome_imagem** pelo nome da imagem criada


## 7. Monitoramento e Testes

### Verifique se o container está rodando:

```bash
sudo docker ps
```

### Veja os logs em tempo real:

```bash
sudo docker logs -f chatbot_juridico
```

Você deverá ver mensagens indicando que:

- PDFs estão sendo carregados do S3  
- Embeddings estão sendo gerados com Titan v2  
- O bot do Telegram está iniciado e aguardando mensagens

---

## Conclusão

Agora seu chatbot jurídico está rodando diretamente na nuvem via EC2 e pronto para responder mensagens no Telegram!
