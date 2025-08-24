import logging
import os

import pika

from consumer import callback


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if not os.path.exists('/tmp/ansible-runner'):
    os.mkdir("/tmp/ansible-runner")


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

logger.info("Connection established")
channel = connection.channel()
channel.queue_declare(queue="worker")
channel.basic_consume(
    queue="worker", on_message_callback=callback, auto_ack=True
)

logger.info("Worker started")
channel.start_consuming()
