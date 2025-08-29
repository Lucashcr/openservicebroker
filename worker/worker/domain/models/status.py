from typing import Literal
from uuid import UUID
from pydantic import BaseModel


class StatusModel(BaseModel):
    operation_id: UUID
    status: Literal['']
