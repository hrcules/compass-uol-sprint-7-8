import streamlit as st
from huggingface_hub import InferenceClient
import PyPDF2
from io import BytesIO

# Configuração da página
st.set_page_config(page_title="Chatbot IA com PDF", page_icon="🤖", layout="wide")

# Título do app
st.title("🤖 Chatbot com Análise de PDF")

# Inicializar o cliente da Hugging Face
HF_TOKEN = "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"
client = InferenceClient(token=HF_TOKEN)

# Função para extrair texto do PDF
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

# Inicializar estados da sessão
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pdf_content" not in st.session_state:
    st.session_state.pdf_content = ""
if "pdf_name" not in st.session_state:
    st.session_state.pdf_name = ""

# Sidebar para upload de PDF
with st.sidebar:
    st.title("📄 Upload de PDF")
    uploaded_file = st.file_uploader("Faça upload de um PDF", type=['pdf'])

    if uploaded_file is not None:
        if uploaded_file.name != st.session_state.pdf_name:
            with st.spinner("Processando PDF..."):
                st.session_state.pdf_content = extract_text_from_pdf(uploaded_file)
                st.session_state.pdf_name = uploaded_file.name
                st.success(f"✅ PDF '{uploaded_file.name}' carregado com sucesso!")

                # Adicionar informação sobre o PDF nas mensagens
                st.session_state.messages.append({
                    "role": "system",
                    "content": f"PDF carregado: {uploaded_file.name}"
                })

    # Mostrar informações do PDF carregado
    if st.session_state.pdf_content:
        st.info(f"📄 **PDF Atual:** {st.session_state.pdf_name}")
        st.metric("Caracteres extraídos", len(st.session_state.pdf_content))

        # Prévia do conteúdo
        with st.expander("📖 Ver prévia do texto"):
            st.text_area("Conteúdo do PDF", st.session_state.pdf_content[:1000] + "...", height=200)

        if st.button("🗑️ Remover PDF"):
            st.session_state.pdf_content = ""
            st.session_state.pdf_name = ""
            st.rerun()

    st.markdown("---")

    # Botão para limpar conversa
    if st.button("🗑️ Limpar Conversa"):
        st.session_state.messages = []
        st.rerun()

    # Estatísticas
    st.metric("Mensagens", len([m for m in st.session_state.messages if m["role"] != "system"]))

    st.markdown("---")
    st.markdown("### 💡 Dicas")
    st.markdown("""
    - Faça upload de um PDF
    - Faça perguntas sobre o conteúdo
    - O bot usa o contexto do PDF
    """)

# Área principal do chat
for message in st.session_state.messages:
    if message["role"] != "system":
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

# Input do usuário
if prompt := st.chat_input("Digite sua mensagem..."):
    # Adicionar mensagem do usuário
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    # Gerar resposta
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""

        try:
            # Preparar contexto com PDF se disponível
            context_messages = []

            if st.session_state.pdf_content:
                # Adicionar contexto do PDF (limitado para não exceder tokens)
                pdf_context = st.session_state.pdf_content[:3000]
                context_messages.append({
                    "role": "system",
                    "content": f"Você tem acesso ao seguinte documento PDF '{st.session_state.pdf_name}':\n\n{pdf_context}\n\nUse este conteúdo para responder perguntas do usuário."
                })

            # Adicionar histórico de mensagens (apenas user/assistant)
            for m in st.session_state.messages:
                if m["role"] in ["user", "assistant"]:
                    context_messages.append({"role": m["role"], "content": m["content"]})

            # Chamar API
            stream = client.chat.completions.create(
                model="meta-llama/Llama-3.2-3B-Instruct",
                messages=context_messages,
                max_tokens=800,
                stream=True,
                temperature=0.7
            )

            # Processar resposta em streaming
            for chunk in stream:
                if hasattr(chunk, 'choices') and len(chunk.choices) > 0:
                    delta = chunk.choices[0].delta
                    if hasattr(delta, 'content') and delta.content:
                        full_response += delta.content
                        message_placeholder.markdown(full_response + "▌")

            message_placeholder.markdown(full_response)

            # Fallback se não obteve resposta
            if not full_response:
                response = client.chat.completions.create(
                    model="meta-llama/Llama-3.2-3B-Instruct",
                    messages=context_messages,
                    max_tokens=800
                )
                full_response = response.choices[0].message.content
                message_placeholder.markdown(full_response)

        except Exception as e:
            full_response = f"❌ Erro: {str(e)}"
            message_placeholder.markdown(full_response)

    # Adicionar resposta ao histórico
    st.session_state.messages.append({"role": "assistant", "content": full_response})