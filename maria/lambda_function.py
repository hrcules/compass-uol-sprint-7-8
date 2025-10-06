import json
import os
import urllib.request
import logging
import base64


logger = logging.getLogger()
logger.setLevel(logging.INFO)


TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
TELEGRAM_SECRET = os.environ.get("TELEGRAM_SECRET")
RAG_BASE_URL = (os.environ.get("RAG_BASE_URL") or "").strip()

TELEGRAM_API_BASE = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}" if TELEGRAM_BOT_TOKEN else None


def _post_json(url: str, payload: dict, timeout: int = 10):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _send_message(chat_id: int, text: str):
    if not TELEGRAM_API_BASE:
        logger.error("Token do Telegram ausente; não foi possível enviar mensagem.")
        return
    url = f"{TELEGRAM_API_BASE}/sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    try:
        return _post_json(url, payload, timeout=10)
    except Exception as e:
        logger.exception("Falha ao enviar mensagem ao Telegram: %s", e)


def _call_rag(question: str) -> str:
    if not RAG_BASE_URL:
        return f"(Stub) Recebi sua pergunta: '{question}'. Quando o RAG publicar um endpoint, plugamos aqui."
    try:
        data = json.dumps({"question": question}).encode("utf-8")
        req = urllib.request.Request(
            RAG_BASE_URL,
            data=data,
            headers={"Content-Type": "application/json"},
        )
        # SLA combinado: 10s
        with urllib.request.urlopen(req, timeout=10) as resp:
            out = json.loads(resp.read().decode("utf-8"))
            return out.get("answer") or "Sem resposta do RAG."
    except Exception as e:
        logger.exception("Erro ao consultar o RAG: %s", e)
        return "Não consegui falar com o RAG agora. Tente novamente em instantes."


def lambda_handler(event, context):
    # Falha cedo se faltar configuração básica
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_SECRET:
        return {"statusCode": 500, "body": "Configuração do servidor ausente (envs)."}

    # Método api
    method = event.get("requestContext", {}).get("http", {}).get("method")
    if method != "POST":
        return {"statusCode": 405, "body": "Method Not Allowed"}

    
    headers = event.get("headers") or {}
    recv_secret = (
        headers.get("x-telegram-bot-api-secret-token")
        or headers.get("X-Telegram-Bot-Api-Secret-Token")
    )
    if recv_secret != TELEGRAM_SECRET:
        logger.warning("Secret inválido recebido: %s", recv_secret)
        return {"statusCode": 403, "body": "Invalid secret"}

    
    try:
        body = event.get("body") or "{}"
        if event.get("isBase64Encoded"):
            body = base64.b64decode(body).decode("utf-8")
        update = json.loads(body)
        logger.info("Update: %s", update)
    except Exception:
        logger.exception("JSON inválido no body")
        return {"statusCode": 400, "body": "Invalid JSON"}

    message = update.get("message") or update.get("edited_message")
    if not message:
        return {"statusCode": 200, "body": "No message to process"}

    chat_id = message["chat"]["id"]
    text = (message.get("text") or "").strip()

    
    if text.startswith("/start"):
        _send_message(chat_id, "Olá! Envie sua pergunta jurídica que buscarei no acervo (RAG).")
        return {"statusCode": 200, "body": "ok"}

    if text.startswith("/help"):
        _send_message(chat_id, "Ex.: 'Qual o prazo do art. X da lei Y?' Eu respondo com base nos documentos.")
        return {"statusCode": 200, "body": "ok"}

    if text.startswith("/status"):
        msg = "RAG conectado" if RAG_BASE_URL else "RAG ainda não conectado"
        _send_message(chat_id, msg)
        return {"statusCode": 200, "body": "ok"}

    if not text:
        _send_message(chat_id, "Envie uma pergunta em texto.")
        return {"statusCode": 200, "body": "ok"}

    # Chama o RAG e responde
    answer = _call_rag(text)
    if len(answer) > 4000:  
        answer = answer[:3990] + "\n[...]"
    _send_message(chat_id, answer)

    return {"statusCode": 200, "body": "ok"}
