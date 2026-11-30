
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.database.models import Booking, Passenger
from backend.auth_routes import get_current_user


router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


# User Dashboard Summary
@router.get("/")
def get_dashboard(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    total_bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id
    ).count()

    confirmed_bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id,
        Booking.status == "confirmed"
    ).count()

    cancelled_bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id,
        Booking.status == "cancelled"
    ).count()

    total_passengers = db.query(Passenger).filter(
        Passenger.user_id == current_user.id
    ).count()

    return {
        "user_name": current_user.full_name,
        "total_bookings": total_bookings,
        "confirmed_bookings": confirmed_bookings,
        "cancelled_bookings": cancelled_bookings,
        "total_passengers": total_passengers
    }
