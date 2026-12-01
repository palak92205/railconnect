
from pydantic import BaseModel, Field


class TrainCreate(BaseModel):
    train_number: str = Field(min_length=1)
    train_name: str = Field(min_length=1)
    source: str = Field(min_length=1)
    destination: str = Field(min_length=1)
    total_seats: int = Field(gt=0)

    departure_time: str = Field(
        pattern=r"^([01]\d|2[0-3]):[0-5]\d$"
    )

    arrival_time: str = Field(
        pattern=r"^([01]\d|2[0-3]):[0-5]\d$"
    )

    fare: int = Field(ge=0)
