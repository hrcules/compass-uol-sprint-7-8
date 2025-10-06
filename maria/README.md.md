Chatbot Jurídico — Bot do Telegram (Webhook via API Gateway + Lambda)

Este módulo entrega o bot do Telegram exposto por API Gateway (HTTP API) e AWS Lambda, empacotado com AWS SAM.
O bot recebe mensagens do Telegram via webhook, chama (quando configurado) um endpoint HTTP do RAG e devolve a resposta ao usuário.

O RAG será exposto como endpoint HTTP e consumido pelo bot via variável RAG_BASE_URL. Enquanto o RAG não estiver publicado, o bot responde com um stub informando que o RAG ainda não foi conectado.

