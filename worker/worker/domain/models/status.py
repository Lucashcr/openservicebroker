from datetime import datetime
from uuid import UUID
from pydantic import BaseModel


class StatusModel(BaseModel):
    operation_id: UUID
    status: str
    timestamp: datetime
