import os

import pika


credentials = pika.PlainCredentials(
    username=os.getenv("RABBITMQ_USERNAME", "devadmin"),
    password=os.getenv("RABBITMQ_PASSWORD", "devpassword"),
)

connection = pika.BlockingConnection(
    pika.ConnectionParameters(
        host=os.getenv("RABBITMQ_HOST", "localhost"),
        credentials=credentials,
    )
)