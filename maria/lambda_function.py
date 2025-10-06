import json
import os
import urllib.request

TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_SECRET = os.environ["TELEGRAM_SECRET"]
RAG_BASE_URL = os.environ.get("RAG_BASE_URL")  # URL RAG
TELEGRAM_API_BASE = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"

def _post_json(url: str, payload: dict):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))

def _send_message(chat_id: int, text: str):
    url = f"{TELEGRAM_API_BASE}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    return _post_json(url, payload)

def _call_rag(question: str) -> str:
    
    if not RAG_BASE_URL:
        return f"(Stub) Recebi sua pergunta: '{question}'. Quando o RAG publicar um endpoint, plugamos aqui."
    try:
        data = json.dumps({"question": question}).encode("utf-8")
        req = urllib.request.Request(RAG_BASE_URL, data=data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            out = json.loads(resp.read().decode("utf-8"))
            return out.get("answer") or "Sem resposta do RAG."
    except Exception as e:
        return f"Erro ao consultar o RAG: {e}"

def lambda_handler(event, context):
    # 1) Checa método POST (HTTP API)
    method = event.get("requestContext", {}).get("http", {}).get("method")
    if method != "POST":
        return {"statusCode": 405, "body": "Method Not Allowed"}

    # 2) Valida segredo do Telegram
    headers = event.get("headers") or {}
    recv_secret = headers.get("x-telegram-bot-api-secret-token")
    if recv_secret != TELEGRAM_SECRET:
        return {"statusCode": 403, "body": "Invalid secret"}

    # 3) Parse do update
    try:
        body = event.get("body") or "{}"
        update = json.loads(body)
    except Exception:
        return {"statusCode": 400, "body": "Invalid JSON"}

    message = update.get("message") or update.get("edited_message")
    if not message:
        # Pode tratar callback_query etc. se quiser
        return {"statusCode": 200, "body": "No message to process"}

    chat_id = message["chat"]["id"]
    text = (message.get("text") or "").strip()

    # 4) Comandos simples
    if text.startswith("/start"):
        _send_message(chat_id, "Olá! Envie sua pergunta jurídica que buscarei no acervo (RAG).")
        return {"statusCode": 200, "body": "ok"}

    if text.startswith("/help"):
        _send_message(chat_id, "Ex.: 'Qual o prazo do art. X da lei Y?'\nEu respondo com base nos documentos.")
        return {"statusCode": 200, "body": "ok"}

    if not text:
        _send_message(chat_id, "Envie uma pergunta em texto.")
        return {"statusCode": 200, "body": "ok"}

    # 5) Chama o RAG e responde
    answer = _call_rag(text)
    if len(answer) > 4000:  
        answer = answer[:3990] + "\n[...]"

    _send_message(chat_id, answer)
    return {"statusCode": 200, "body": "ok"}
