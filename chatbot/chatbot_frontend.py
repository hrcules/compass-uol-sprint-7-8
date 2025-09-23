import streamlit as st
import chatbot_rag as demo 

st.title("Olá! Esse é o Chatbot Juridinho 🤓")

chain = demo.initialize_rag_chain()


if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []


for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["text"])

# entrada do usuário
input_text = st.chat_input("Converse com o Juridinho sobre o documento!")

if input_text:
    # Exibe a mensagem do usuário na interface
    with st.chat_message("user"):
        st.markdown(input_text)
    
    # Adiciona a mensagem do usuário ao histórico
    st.session_state.chat_history.append({"role": "user", "text": input_text})

    #Resposta para o prompt
    chat_response = demo.get_rag_response(chain, input_text)

    # Exibe a resposta do assistente na interface
    with st.chat_message("assistant"):
        st.markdown(chat_response)
    
    # Adiciona a resposta do assistente ao histórico
    st.session_state.chat_history.append({"role": "assistant", "text": chat_response})