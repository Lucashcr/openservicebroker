from datetime import UTC, datetime
from functools import partial
import logging
import os
from pathlib import Path
import re
from typing import cast

import ansible_runner
import pydantic

from worker.domain.models.message import MessageModel
from worker.domain.models.status import StatusModel
from worker.domain.services.publisher import publish_status


def event_callback(event_data, event_list):
    event_list.append(event_data)


def status_callback(status_data, runner_config, operation_id):
    status_message = StatusModel(
        operation_id=operation_id,
        timestamp=datetime.now(tz=UTC),
        status=status_data["status"],
    )
    publish_status(status_message)


if not os.path.exists("/tmp/ansible-runner"):
    os.mkdir("/tmp/ansible-runner")


DEBUG = bool(os.getenv("DEBUG", False))
VOLUMES_DIR = Path.cwd().absolute().parent if DEBUG else Path("/volumes")

def callback(ch, method, properties, body):
    global VOLUMES_DIR

    try:
        message = MessageModel.model_validate_json(body)
        logging.debug("Message processed")

        envvars = {
            "DOCKER_ENVIRONMENT": os.getenv("DOCKER_ENVIRONMENT", ""),
        }
        if docker_host := os.getenv("DOCKER_HOST"):
            envvars["DOCKER_HOST"] = docker_host

        SERVICE_ID_REGEX = r"^(.+)-v(\d+)$"
        m = re.match(SERVICE_ID_REGEX, message.service_id)
        if not m:
            logging.error(f"Invalid service ID: {message.service_id}")
            return

        offer, major = m.groups()

        playbook_path = VOLUMES_DIR / f"apbs/{offer}/v{major}/{message.operation}.yml"
        if not playbook_path.exists():
            logging.error(f"Operation {message.operation} does not exists")

        playbook_roles_path = playbook_path.parent / "roles"
        base_roles_path = VOLUMES_DIR / "apbs/roles"

        events = []

        runner = ansible_runner.run(
            private_data_dir="/tmp/ansible-runner",
            playbook=str(playbook_path),
            extravars={
                "instance_id": str(message.instance_id),
                "inputs": message.parameters,
            },
            envvars=envvars,
            roles_path=[str(playbook_roles_path), str(base_roles_path)],
            verbosity=int(os.getenv("ANSIBLE_VERBOSITY", 0)),
            quiet=bool(os.getenv("ANSIBLE_QUIET", True)),
            inventory="localhost",
            event_handler=partial(event_callback, event_list=events),
            status_handler=partial(status_callback, operation_id=message.operation_id),
        )

        runner = cast(ansible_runner.Runner, runner)
        outputs = runner.get_fact_cache('localhost').get("outputs", {})

        results = {
            "_id": runner.config.ident,
            "service_id": message.service_id,
            "instance_id": str(message.instance_id),
            "operation_id": str(message.operation_id),
            "playbook": runner.config.playbook,
            "stats": runner.stats,
            "inputs": message.parameters,
            "outputs": outputs,
            "events": events,
        }

        # print(json.dumps(results))
    except pydantic.ValidationError as e:
        errors = e.errors()
        logging.error(f"Error processing message: {errors}")
