from pydantic import BaseModel, Field


class TrainCreate(BaseModel):
    train_number: str = Field(min_length=1)
    train_name: str = Field(min_length=1)
    source: str = Field(min_length=1)
    destination: str = Field(min_length=1)
    total_seats: int = Field(gt=0)