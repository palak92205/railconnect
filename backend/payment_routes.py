
import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.database.models import Payment, Booking, User
from backend.auth_routes import get_current_user


router = APIRouter(
    prefix="/payments",
    tags=["Payments"]
)


# Create Payment
@router.post("/")
def create_payment(
    booking_id: int,
    amount: int,
    payment_method: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    payment_method = payment_method.strip().lower()

    if not payment_method:
        raise HTTPException(
            status_code=400,
            detail="Payment method cannot be empty"
        )

    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.status != "confirmed":
        raise HTTPException(
            status_code=400,
            detail="Payment cannot be made for this booking"
        )

    existing_payment = db.query(Payment).filter(
        Payment.booking_id == booking_id
    ).first()

    if existing_payment:
        raise HTTPException(
            status_code=400,
            detail="Payment already exists for this booking"
        )

    if amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Amount must be greater than zero"
        )

    transaction_id = "TXN" + secrets.token_hex(6).upper()

    new_payment = Payment(
        booking_id=booking_id,
        amount=amount,
        payment_method=payment_method,
        transaction_id=transaction_id,
        payment_status="pending"
    )

    db.add(new_payment)
    db.commit()
    db.refresh(new_payment)

    return new_payment


# Get Payment Details
@router.get("/{payment_id}")
def get_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    payment = db.query(Payment).join(Booking).filter(
        Payment.id == payment_id,
        Booking.user_id == current_user.id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    return payment


# Update Payment Status
@router.put("/{payment_id}/status")
def update_payment_status(
    payment_id: int,
    payment_status: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    payment_status = payment_status.strip().lower()

    payment = db.query(Payment).join(Booking).filter(
        Payment.id == payment_id,
        Booking.user_id == current_user.id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment not found"
        )

    if payment.payment_status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Payment status has already been updated"
        )

    if payment_status not in ["success", "failed"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid payment status"
        )

    payment.payment_status = payment_status

    db.commit()
    db.refresh(payment)

    return payment
