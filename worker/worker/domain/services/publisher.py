from worker.domain.models.status import StatusModel
from worker.infra.rabbitmq.connection import connection


channel = connection.channel()


def publish_status(status_message: StatusModel):
    channel.queue_declare("status")
    channel.basic_publish(
        "",
        "status",
        body=status_message.model_dump_json()
    )
