import boto3
import datetime
import os

class CloudWatchLogger:
    def __init__(self, log_group_name, log_stream_name_prefix, region_name):
        self.client = boto3.client('logs', region_name=region_name)
        self.log_group = log_group_name
        self.log_stream = f'{log_stream_name_prefix}-{datetime.datetime.now().strftime("%Y-%m-%d")}'

        self._inicializar_log_stream()

    def _inicializar_log_stream(self):
        try:
            self.client.create_log_group(logGroupName=self.log_group)
        except self.client.exceptions.ResourceAlreadyExistsException:
            pass

        try:
            self.client.create_log_stream(logGroupName=self.log_group, logStreamName=self.log_stream)
        except self.client.exceptions.ResourceAlreadyExistsException:
            pass

    def log(self, message):
        timestamp = int(datetime.datetime.now().timestamp() * 1000)
        try:
            self.client.put_log_events(
                logGroupName=self.log_group,
                logStreamName=self.log_stream,
                logEvents=[{'timestamp': timestamp, 'message': message}]
            )
        except Exception as e:
            print(f'❌ Erro ao enviar log para o CloudWatch: {e}')