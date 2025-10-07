# 🧠 Módulo LLMChain

## 📘 Descrição

O arquivo **`llm_chain.py`** define a classe **`LLMChain`**, que configura um modelo de linguagem da **AWS Bedrock** para processar textos com base em um contexto fornecido.  
O código também registra logs para acompanhar a execução e eventuais erros.

---

## ⚙️ Tecnologias Utilizadas  

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white&style=flat)
![AWS Bedrock](https://img.shields.io/badge/AWS_Bedrock-FF9900?logo=amazon-aws&logoColor=white&style=flat)
![Amazon Titan](https://img.shields.io/badge/Amazon_Titan-232F3E?logo=amazon-aws&logoColor=white&style=flat)
![LangChain](https://img.shields.io/badge/LangChain-000000?style=flat)
![Boto3](https://img.shields.io/badge/Boto3-232F3E?logo=python&logoColor=white&style=flat)
![Logging](https://img.shields.io/badge/Python_Logging-FFD43B?logo=python&logoColor=black&style=flat)

- **Python** → linguagem principal utilizada.  
- **AWS Bedrock** → serviço usado para acesso ao modelo Titan.  
- **Amazon Titan Text Express** → modelo de linguagem configurado para gerar respostas.  
- **LangChain** → biblioteca usada para criar a cadeia de geração e recuperação.  
- **Boto3** → cliente AWS para comunicação com o Bedrock.  
- **Logging** → registro de eventos e erros de execução.  

---

## 💬 Prompt Template

O *prompt* define o comportamento do assistente jurídico:

> “Você é um assistente jurídico especializado. Sua função é responder perguntas com base exclusivamente no contexto fornecido.”

O texto também instrui o modelo a ser **preciso**, **técnico** e a responder **“Não encontrei informações suficientes...”** caso o contexto não traga a resposta.

---



