import os

import pika


credentials = pika.PlainCredentials(
    username=os.getenv("RABBITMQ_USERNAME", ""),
    password=os.getenv("RABBITMQ_PASSWORD", ""),
)

connection = pika.BlockingConnection(
    pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", ""),
        port=os.getenv("RABBITMQ_PORT", ""),
        credentials=credentials,
    )
)