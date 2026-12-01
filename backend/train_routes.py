
from datetime import date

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


# Get All Active Trains
@router.get("/")
def get_trains(db: Session = Depends(get_db)):
    return db.query(Train).filter(
        Train.is_active == True
    ).all()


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
        fare=train_data.fare,
        is_active=True
    )

    db.add(new_train)
    db.commit()
    db.refresh(new_train)

    return new_train


# Search Active Trains with Journey Date and Seat Availability
@router.get("/search")
def search_trains(
    source: str | None = None,
    destination: str | None = None,
    train_number: str | None = None,
    train_name: str | None = None,
    journey_date: date | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Train).filter(
        Train.is_active == True
    )

    if source:
        query = query.filter(
            Train.source.ilike(f"%{source}%")
        )

    if destination:
        query = query.filter(
            Train.destination.ilike(f"%{destination}%")
        )

    if train_number:
        query = query.filter(
            Train.train_number.ilike(f"%{train_number}%")
        )

    if train_name:
        query = query.filter(
            Train.train_name.ilike(f"%{train_name}%")
        )

    trains = query.all()

    search_results = []

    for train in trains:

        # Calculate date-wise seat availability
        if journey_date:
            booked_seats = db.query(Booking).filter(
                Booking.train_id == train.id,
                Booking.journey_date == journey_date,
                Booking.status == "confirmed"
            ).count()

            available_seats = max(
                train.total_seats - booked_seats,
                0
            )
        else:
            booked_seats = None
            available_seats = None

        search_results.append({
            "id": train.id,
            "train_number": train.train_number,
            "train_name": train.train_name,
            "source": train.source,
            "destination": train.destination,
            "departure_time": train.departure_time,
            "arrival_time": train.arrival_time,
            "fare": train.fare,
            "total_seats": train.total_seats,
            "journey_date": journey_date,
            "booked_seats": booked_seats,
            "available_seats": available_seats,
            "is_active": train.is_active
        })

    return {
        "total_trains": len(search_results),
        "journey_date": journey_date,
        "trains": search_results
    }


# Get Train Details
@router.get("/{train_id}")
def get_train_details(
    train_id: int,
    db: Session = Depends(get_db)
):
    train = db.query(Train).filter(
        Train.id == train_id,
        Train.is_active == True
    ).first()

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Active train not found"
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


# Deactivate Train - Admin Only
@router.put("/{train_id}/deactivate")
def deactivate_train(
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

    if not train.is_active:
        raise HTTPException(
            status_code=400,
            detail="Train is already deactivated"
        )

    train.is_active = False
    db.commit()
    db.refresh(train)

    return {
        "message": "Train deactivated successfully",
        "train_id": train.id,
        "is_active": train.is_active
    }


# Activate Train - Admin Only
@router.put("/{train_id}/activate")
def activate_train(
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

    if train.is_active:
        raise HTTPException(
            status_code=400,
            detail="Train is already active"
        )

    train.is_active = True
    db.commit()
    db.refresh(train)

    return {
        "message": "Train activated successfully",
        "train_id": train.id,
        "is_active": train.is_active
    }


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
