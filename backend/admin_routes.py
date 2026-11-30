
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.database.models import (
    Booking,
    User,
    Train,
    Payment,
    Refund
)
from backend.auth_routes import get_current_admin


router = APIRouter(prefix="/admin", tags=["Admin"])


# Get All Bookings
@router.get("/bookings")
def get_all_bookings(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    bookings = db.query(Booking).order_by(Booking.id.desc()).all()

    result = []

    for booking in bookings:
        result.append({
            "booking_id": booking.id,
            "pnr_number": booking.pnr_number,
            "user_name": booking.user.full_name if booking.user else None,
            "passenger_name": booking.passenger.name,
            "train_name": booking.train.train_name,
            "train_number": booking.train.train_number,
            "source": booking.train.source,
            "destination": booking.train.destination,
            "journey_date": booking.journey_date,
            "seat_number": booking.seat_number.strip(),
            "booking_status": booking.status
        })

    return {
        "admin_name": current_admin.full_name,
        "total_bookings": len(result),
        "bookings": result
    }


# Get All Users
@router.get("/users")
def get_all_users(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    users = db.query(User).order_by(User.id.desc()).all()

    result = []

    for user in users:
        result.append({
            "user_id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "role": user.role,
            "is_active": user.is_active
        })

    return {
        "admin_name": current_admin.full_name,
        "total_users": len(result),
        "users": result
    }


# Deactivate User
@router.put("/users/{user_id}/deactivate")
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    if user_id == current_admin.id:
        raise HTTPException(
            status_code=400,
            detail="Admin cannot deactivate own account"
        )

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if not user.is_active:
        raise HTTPException(
            status_code=400,
            detail="User account is already deactivated"
        )

    user.is_active = False
    db.commit()
    db.refresh(user)

    return {
        "message": "User account deactivated successfully",
        "user_id": user.id,
        "full_name": user.full_name,
        "is_active": user.is_active
    }


# Activate User
@router.put("/users/{user_id}/activate")
def activate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.is_active:
        raise HTTPException(
            status_code=400,
            detail="User account is already active"
        )

    user.is_active = True
    db.commit()
    db.refresh(user)

    return {
        "message": "User account activated successfully",
        "user_id": user.id,
        "full_name": user.full_name,
        "is_active": user.is_active
    }


# Admin Dashboard Statistics
@router.get("/dashboard")
def get_admin_dashboard(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    return {
        "admin_name": current_admin.full_name,

        "total_users": db.query(User).count(),
        "active_users": db.query(User).filter(
            User.is_active.is_(True)
        ).count(),
        "inactive_users": db.query(User).filter(
            User.is_active.is_(False)
        ).count(),

        "total_trains": db.query(Train).count(),

        "total_bookings": db.query(Booking).count(),
        "confirmed_bookings": db.query(Booking).filter(
            Booking.status == "confirmed"
        ).count(),
        "cancelled_bookings": db.query(Booking).filter(
            Booking.status == "cancelled"
        ).count(),

        "total_payments": db.query(Payment).count(),
        "successful_payments": db.query(Payment).filter(
            Payment.payment_status == "success"
        ).count(),

        "total_refunds": db.query(Refund).count(),
        "successful_refunds": db.query(Refund).filter(
            Refund.refund_status == "success"
        ).count()
    }
