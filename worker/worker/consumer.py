import logging
import os
from pathlib import Path
import re
from typing import cast

import ansible_runner
import pydantic

from models import MessageModel


BASE_DIR = Path.cwd().absolute()

def callback(ch, method, properties, body):
    global BASE_DIR

    logging.debug(f"Recieved body: {body}")
    try:
        message = MessageModel.model_validate_json(body)
        logging.debug(f" Processed message: {message}")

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

        playbook_path = BASE_DIR.parent / f"apbs/{offer}/v{major}/{message.operation}.yml"
        playbook_roles_path = playbook_path.parent / "roles"
        base_roles_path = BASE_DIR.parent / "apbs/roles"

        result = ansible_runner.run(
            private_data_dir="/tmp/ansible-runner",
            playbook=str(playbook_path),
            extravars={
                "instance_id": str(message.instance_id),
                "inputs": message.parameters,
            },
            envvars=envvars,
            roles_path=[str(playbook_roles_path), str(base_roles_path)],
            verbosity=int(os.getenv("ANSIBLE_VERBOSITY", 0)),
            quiet=bool(os.getenv("ANSIBLE_QUIET", False)),
            inventory="localhost",
        )

        result = cast(ansible_runner.Runner, result)
        hostvars = result.get_fact_cache('localhost')
        print(hostvars.get("outputs"))
    except pydantic.ValidationError as e:
        errors = e.errors()
        logging.error(f"Error processing message: {errors}")
