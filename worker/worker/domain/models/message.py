from typing import Any, Optional
from uuid import UUID
from pydantic import BaseModel


class MessageModel(BaseModel):
    service_id: str
    plan_id: str = "default"
    instance_id: UUID
    operation_id: UUID
    operation: str
    parameters: Optional[dict[str, Any]] = {}

    def __str__(self) -> str:
        return f"MessageModel(service_id={self.service_id}, plan_id={self.plan_id}, instance_id={self.instance_id}, operation={self.operation})"
