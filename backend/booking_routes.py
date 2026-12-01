
import secrets
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.database.db import get_db
from backend.database.models import Booking, Train, Passenger, User
from backend.auth_routes import get_current_user


router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"]
)


# Generate Seat Numbers (100 seats per coach)
def generate_seat_numbers(total_seats: int):
    seats = []

    for seat in range(total_seats):
        coach_number = (seat // 100) + 1
        seat_number = (seat % 100) + 1

        seats.append(
            f"S{coach_number}-{seat_number:02d}"
        )

    return seats


# Generate Unique 10 Digit PNR
def generate_pnr(db: Session):
    while True:
        pnr = str(secrets.randbelow(9000000000) + 1000000000)

        existing_pnr = db.query(Booking).filter(
            Booking.pnr_number == pnr
        ).first()

        if not existing_pnr:
            return pnr


# Get All Bookings of Logged-in User
@router.get("/")
def get_bookings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id
    ).all()

    return bookings


# Get Detailed Booking History
@router.get("/history")
def get_booking_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    bookings = db.query(Booking).filter(
        Booking.user_id == current_user.id
    ).order_by(
        Booking.journey_date.desc(),
        Booking.id.desc()
    ).all()

    booking_history = []

    for booking in bookings:
        booking_history.append({
            "booking_id": booking.id,
            "pnr_number": booking.pnr_number,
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
        "user_name": current_user.full_name,
        "total_bookings": len(booking_history),
        "booking_history": booking_history
    }


# Book a Train Ticket
@router.post("/")
def book_ticket(
    train_id: int,
    passenger_id: int,
    journey_date: date,
    seat_number: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # 1. Validate seat number
    seat_number = seat_number.strip().upper()

    if not seat_number:
        raise HTTPException(
            status_code=400,
            detail="Seat number cannot be empty"
        )

    # 2. Prevent past journey dates
    if journey_date < date.today():
        raise HTTPException(
            status_code=400,
            detail="Journey date cannot be in the past"
        )

    # 3. Check train existence
    train = db.query(Train).filter(
        Train.id == train_id
    ).first()

    if not train:
        raise HTTPException(
            status_code=404,
            detail="Train not found"
        )

    # 4. Prevent booking inactive trains
    if not train.is_active:
        raise HTTPException(
            status_code=400,
            detail="This train is currently inactive and cannot be booked"
        )

    # 5. Check passenger ownership
    passenger = db.query(Passenger).filter(
        Passenger.id == passenger_id,
        Passenger.user_id == current_user.id
    ).first()

    if not passenger:
        raise HTTPException(
            status_code=404,
            detail="Passenger not found"
        )

    # 6. Validate seat number
    valid_seats = generate_seat_numbers(train.total_seats)

    if seat_number not in valid_seats:
        raise HTTPException(
            status_code=400,
            detail="Invalid seat number"
        )

    # 7. Check whether seat is already booked
    existing_booking = db.query(Booking).filter(
        Booking.train_id == train_id,
        Booking.journey_date == journey_date,
        Booking.seat_number == seat_number,
        Booking.status == "confirmed"
    ).first()

    if existing_booking:
        raise HTTPException(
            status_code=409,
            detail="Seat is already booked. Please select another seat."
        )

    # 8. Count confirmed bookings
    booked_seats = db.query(Booking).filter(
        Booking.train_id == train_id,
        Booking.journey_date == journey_date,
        Booking.status == "confirmed"
    ).count()

    # 9. Check train capacity
    available_seats = train.total_seats - booked_seats

    if available_seats <= 0:
        raise HTTPException(
            status_code=400,
            detail="No seats available"
        )

    # 10. Generate PNR
    pnr = generate_pnr(db)

    # 11. Create booking
    new_booking = Booking(
        pnr_number=pnr,
        train_id=train_id,
        passenger_id=passenger_id,
        user_id=current_user.id,
        journey_date=journey_date,
        seat_number=seat_number,
        status="confirmed"
    )

    db.add(new_booking)

    # 12. Commit booking safely
    try:
        db.commit()
        db.refresh(new_booking)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Seat is already booked. Please select another seat."
        )

    return new_booking


# Cancel Own Train Ticket
@router.put("/{booking_id}/cancel")
def cancel_booking(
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

    if booking.status == "cancelled":
        raise HTTPException(
            status_code=400,
            detail="Booking is already cancelled"
        )

    booking.status = "cancelled"

    db.commit()
    db.refresh(booking)

    return {
        "message": "Ticket cancelled successfully",
        "booking_id": booking.id,
        "pnr_number": booking.pnr_number,
        "status": booking.status
    }


# Get Own Booking Status
@router.get("/{booking_id}/status")
def get_booking_status(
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

    return {
        "booking_id": booking.id,
        "pnr_number": booking.pnr_number,
        "train_id": booking.train_id,
        "passenger_id": booking.passenger_id,
        "journey_date": booking.journey_date,
        "seat_number": booking.seat_number,
        "status": booking.status
    }


# Check Available Seat Count
@router.get("/availability")
def check_seat_availability(
    train_id: int,
    journey_date: date,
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

    if not train.is_active:
        raise HTTPException(
            status_code=400,
            detail="This train is currently inactive"
        )

    booked_seats = db.query(Booking).filter(
        Booking.train_id == train_id,
        Booking.journey_date == journey_date,
        Booking.status == "confirmed"
    ).count()

    available_seats = max(
        train.total_seats - booked_seats,
        0
    )

    return {
        "train_id": train.id,
        "train_name": train.train_name,
        "journey_date": journey_date,
        "total_seats": train.total_seats,
        "booked_seats": booked_seats,
        "available_seats": available_seats
    }


# Get Exact Available Seat Numbers
@router.get("/available-seats")
def get_available_seats(
    train_id: int,
    journey_date: date,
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

    if not train.is_active:
        raise HTTPException(
            status_code=400,
            detail="This train is currently inactive"
        )

    all_seats = generate_seat_numbers(train.total_seats)

    booked_seats = db.query(Booking.seat_number).filter(
        Booking.train_id == train_id,
        Booking.journey_date == journey_date,
        Booking.status == "confirmed"
    ).all()

    booked_seat_numbers = {
        booking.seat_number.strip()
        for booking in booked_seats
    }

    available_seats = [
        seat for seat in all_seats
        if seat not in booked_seat_numbers
    ]

    return {
        "train_id": train.id,
        "train_name": train.train_name,
        "journey_date": journey_date,
        "total_seats": train.total_seats,
        "booked_seats": len(booked_seat_numbers),
        "available_seats_count": len(available_seats),
        "available_seat_numbers": available_seats
    }


# Check Ticket Details Using PNR
@router.get("/pnr/{pnr_number}")
def get_ticket_by_pnr(
    pnr_number: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    booking = db.query(Booking).filter(
        Booking.pnr_number == pnr_number.strip(),
        Booking.user_id == current_user.id
    ).first()

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return {
        "pnr_number": booking.pnr_number,
        "booking_id": booking.id,
        "passenger_name": booking.passenger.name,
        "train_name": booking.train.train_name,
        "train_number": booking.train.train_number,
        "source": booking.train.source,
        "destination": booking.train.destination,
        "journey_date": booking.journey_date,
        "seat_number": booking.seat_number.strip(),
        "status": booking.status
    }


# Generate E-Ticket
@router.get("/{booking_id}/ticket")
def generate_e_ticket(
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

    return {
        "ticket": {
            "pnr_number": booking.pnr_number,
            "booking_id": booking.id,
            "booking_status": booking.status,
            "journey_date": booking.journey_date,
            "seat_number": booking.seat_number.strip()
        },
        "passenger": {
            "name": booking.passenger.name,
            "age": booking.passenger.age,
            "gender": booking.passenger.gender,
            "phone": booking.passenger.phone.strip()
        },
        "train": {
            "train_number": booking.train.train_number,
            "train_name": booking.train.train_name,
            "source": booking.train.source,
            "destination": booking.train.destination
        },
        "payment": {
            "amount": booking.payment.amount if booking.payment else None,
            "payment_method": booking.payment.payment_method if booking.payment else None,
            "payment_status": booking.payment.payment_status if booking.payment else "not paid",
            "transaction_id": booking.payment.transaction_id if booking.payment else None
        }
    }
