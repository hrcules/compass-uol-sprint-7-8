Chatbot de PDF com AWS Bedrock

Este projeto cria um chatbot interativo capaz de responder perguntas sobre PDFs enviados pelo usuário, usando modelos de linguagem da Hugging Face (como LLaMA) integrados via AWS Bedrock.

🛠️ Pré-requisitos

Python 3.9 ou superior

Conta AWS com acesso ao Bedrock

Token da Hugging Face (HF_TOKEN)

Instalação de Dependências
pip install streamlit huggingface_hub PyPDF2

📦 Funcionalidades

Upload de PDF: Área na sidebar para envio de arquivos.

Extração de Texto: Processa automaticamente todas as páginas.

Contexto Inteligente: O bot responde perguntas usando o conteúdo do PDF.

Prévia: Permite visualizar o texto extraído.

Estatísticas: Mostra quantidade de caracteres processados.

Gerenciamento: Permite remover PDF ou limpar a conversa.

💡 Como Usar

Execute o aplicativo Streamlit:

streamlit run app.py


Faça upload de um PDF na sidebar.

Aguarde o processamento do arquivo.

Faça perguntas sobre o conteúdo do PDF e obtenha respostas baseadas no contexto.

🔗 Integração com AWS Bedrock + Hugging Face
from huggingface_hub import InferenceClient

HF_TOKEN = "SEU_TOKEN_AQUI"
client = InferenceClient(HF_TOKEN)

            if not full_response:
                response = client.chat.completions.create(
                    model="meta-llama/Llama-3.2-3B-Instruct",
                    messages=context_messages,
                    max_tokens=800
                )


A função gerar_resposta envia o texto extraído do PDF para o modelo LLaMA e retorna a resposta.

📖 Extração de Texto do PDF
import PyPDF2

def extract_text_from_pdf(pdf_file):
    try:
        pdf_reader = PyPDF2.PdfReader(BytesIO(pdf_file.read()))
        text = ""
        for page_num, page in enumerate(pdf_reader.pages):
            page_text = page.extract_text()
            text += f"\n--- Página {page_num + 1} ---\n{page_text}"
        return text
    except Exception as e:
        return f"Erro ao processar PDF: {str(e)}"