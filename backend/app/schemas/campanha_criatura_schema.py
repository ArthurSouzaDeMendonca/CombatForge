
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CampanhaCriaturaResponse(BaseModel):
    campanha_id: int
    criatura_id: int
    data_adicao: datetime

    model_config = ConfigDict(from_attributes=True)
