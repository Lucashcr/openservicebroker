import os

import pika

from consumer import callback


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

channel = connection.channel()
channel.queue_declare(queue="worker")
channel.basic_consume(
    queue="worker",
    on_message_callback=callback,
    auto_ack=True,
)

channel.start_consuming()
