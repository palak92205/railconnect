
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.database.models import Passenger, User
from backend.auth_routes import get_current_user


router = APIRouter(
    prefix="/passengers",
    tags=["Passengers"]
)


# Get Logged-in User's Passengers
@router.get("/")
def get_passengers(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    passengers = db.query(Passenger).filter(
        Passenger.user_id == current_user.id
    ).all()

    return passengers


# Add New Passenger
@router.post("/")
def add_passenger(
    name: str,
    age: int,
    gender: str,
    phone: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_passenger = Passenger(
        name=name,
        age=age,
        gender=gender,
        phone=phone,
        user_id=current_user.id
    )

    db.add(new_passenger)
    db.commit()
    db.refresh(new_passenger)

    return new_passenger


# Get Passenger by ID (Only Own Passenger)
@router.get("/{passenger_id}")
def get_passenger(
    passenger_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    passenger = db.query(Passenger).filter(
        Passenger.id == passenger_id,
        Passenger.user_id == current_user.id
    ).first()

    if not passenger:
        raise HTTPException(
            status_code=404,
            detail="Passenger not found"
        )

    return passenger
