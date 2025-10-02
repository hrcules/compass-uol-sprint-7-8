import boto3
import logging

# Configuração básica do CloudWatch
cloudwatch_logs = boto3.client("logs", region_name="us-east-1")


def setup_cloudwatch():
    try:
        # Aqui ele cria o grupo de logs no CloudWatch
        cloudwatch_logs.create_log_group(logGroupName="/aws/chatbot-juridico")
    except:
        # Esse except aqui é para se caso já existir, passar
        pass

    try:
        # Aqui ele cria o stream de logs dentro do grupo
        cloudwatch_logs.create_log_stream(
            logGroupName="/aws/chatbot-juridico", logStreamName="bot-logs"
        )
    except:

        pass


def log_to_cloudwatch(message):
    try:
        # Aqui ele envia a mensagem para o CloudWatch
        cloudwatch_logs.put_log_events(
            logGroupName="/aws/chatbot-juridico",
            logStreamName="bot-logs",
            logEvents=[
                {
                    "timestamp": int(__import__("time").time() * 1000),
                    "message": message,
                }
            ],
        )
    except:

        pass
