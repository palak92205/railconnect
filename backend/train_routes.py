
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.database.models import Train, Booking
from backend.schemas.train_schema import TrainCreate
from backend.auth_routes import get_current_admin


router = APIRouter(
    prefix="/trains",
    tags=["Trains"]
)


# Get All Trains
@router.get("/")
def get_trains(db: Session = Depends(get_db)):
    return db.query(Train).all()


# Add New Train - Admin Only
@router.post("/")
def add_train(
    train_data: TrainCreate,
    db: Session = Depends(get_db),
    current_admin=Depends(get_current_admin)
):
    existing_train = db.query(Train).filter(
        Train.train_number == train_data.train_number
    ).first()

    if existing_train:
        raise HTTPException(
            status_code=400,
            detail="Train number already exists"
        )

    new_train = Train(
        train_number=train_data.train_number,
        train_name=train_data.train_name,
        source=train_data.source,
        destination=train_data.destination,
        total_seats=train_data.total_seats,
        departure_time=train_data.departure_time,
        arrival_time=train_data.arrival_time,
        fare=train_data.fare
    )

    db.add(new_train)
    db.commit()
    db.refresh(new_train)

    return new_train


# Search Trains
@router.get("/search")
def search_trains(
    source: str | None = None,
    destination: str | None = None,
    train_number: str | None = None,
    train_name: str | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Train)

    if source:
        query = query.filter(Train.source.ilike(f"%{source}%"))

    if destination:
        query = query.filter(Train.destination.ilike(f"%{destination}%"))

    if train_number:
        query = query.filter(Train.train_number.ilike(f"%{train_number}%"))

    if train_name:
        query = query.filter(Train.train_name.ilike(f"%{train_name}%"))

    return query.all()


# Get Train Details
@router.get("/{train_id}")
def get_train_details(
    train_id: int,
    db: Session = Depends(get_db)
):
    train = db.query(Train).filter(
        Train.id == train_id
    ).first()

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Train not found"
        )

    return train


# Update Train - Admin Only
@router.put("/{train_id}")
def update_train(
    train_id: int,
    train_data: TrainCreate,
    db: Session = Depends(get_db),
    current_admin=Depends(get_current_admin)
):
    train = db.query(Train).filter(
        Train.id == train_id
    ).first()

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Train not found"
        )

    existing_train = db.query(Train).filter(
        Train.train_number == train_data.train_number,
        Train.id != train_id
    ).first()

    if existing_train:
        raise HTTPException(
            status_code=400,
            detail="Train number already exists"
        )

    train.train_number = train_data.train_number
    train.train_name = train_data.train_name
    train.source = train_data.source
    train.destination = train_data.destination
    train.total_seats = train_data.total_seats
    train.departure_time = train_data.departure_time
    train.arrival_time = train_data.arrival_time
    train.fare = train_data.fare

    db.commit()
    db.refresh(train)

    return train


# Delete Train - Admin Only + Booking Protection
@router.delete("/{train_id}")
def delete_train(
    train_id: int,
    db: Session = Depends(get_db),
    current_admin=Depends(get_current_admin)
):
    train = db.query(Train).filter(
        Train.id == train_id
    ).first()

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Train not found"
        )

    existing_booking = db.query(Booking.id).filter(
        Booking.train_id == train_id
    ).first()

    if existing_booking:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete train because bookings exist"
        )

    db.delete(train)
    db.commit()

    return {
        "message": "Train deleted successfully"
    }
