from worker.domain.services.consumer import callback
from connection import connection


channel = connection.channel()
channel.queue_declare(queue="worker")
channel.basic_consume(
    queue="worker",
    on_message_callback=callback,
    auto_ack=True,
)

channel.start_consuming()
