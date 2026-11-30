
import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database.db import get_db
from backend.database.models import Refund, Booking, Payment, User
from backend.auth_routes import get_current_user


router = APIRouter(
    prefix="/refunds",
    tags=["Refunds"]
)


# Create Refund
@router.post("/")
def create_refund(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    booking = db.query(Booking).filter(
        Booking.id == booking_id,
        Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    if booking.status != "cancelled":
        raise HTTPException(
            status_code=400,
            detail="Please cancel the ticket before requesting a refund"
        )

    payment = db.query(Payment).filter(
        Payment.booking_id == booking_id
    ).first()

    if not payment or payment.payment_status != "success":
        raise HTTPException(
            status_code=400,
            detail="Successful payment not found"
        )

    existing_refund = db.query(Refund).filter(
        Refund.booking_id == booking_id
    ).first()

    if existing_refund:
        raise HTTPException(
            status_code=400,
            detail="Refund already exists for this booking"
        )

    refund_transaction_id = "REF" + secrets.token_hex(6).upper()

    new_refund = Refund(
        booking_id=booking_id,
        refund_amount=payment.amount,
        refund_status="pending",
        refund_transaction_id=refund_transaction_id
    )

    db.add(new_refund)
    db.commit()
    db.refresh(new_refund)

    return new_refund


# Get Refund Details
@router.get("/{refund_id}")
def get_refund(
    refund_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    refund = db.query(Refund).join(Booking).filter(
        Refund.id == refund_id,
        Booking.user_id == current_user.id
    ).first()

    if not refund:
        raise HTTPException(
            status_code=404,
            detail="Refund not found"
        )

    return refund


# Update Refund Status (Admin Only)
@router.put("/{refund_id}/status")
def update_refund_status(
    refund_id: int,
    refund_status: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only admin can update refund status"
        )

    refund_status = refund_status.strip().lower()

    refund = db.query(Refund).filter(
        Refund.id == refund_id
    ).first()

    if not refund:
        raise HTTPException(
            status_code=404,
            detail="Refund not found"
        )

    if refund.refund_status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Refund status has already been updated"
        )

    if refund_status not in ["success", "failed"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid refund status"
        )

    refund.refund_status = refund_status

    db.commit()
    db.refresh(refund)

    return refund
