
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    Date,
    Index,
    text,
    Boolean
)
from sqlalchemy.orm import relationship

from backend.database.db import Base


# Train Table
class Train(Base):
    __tablename__ = "trains"

    id = Column(Integer, primary_key=True, index=True)
    train_number = Column(String, unique=True, nullable=False)
    train_name = Column(String, nullable=False)
    source = Column(String, nullable=False)
    destination = Column(String, nullable=False)
    total_seats = Column(Integer, nullable=False)

    # Train Timing and Fare
    departure_time = Column(String(10), default="00:00")
    arrival_time = Column(String(10), default="00:00")
    fare = Column(Integer, default=0)

    # Train Activation Status
    is_active = Column(
        Boolean,
        default=True,
        nullable=False,
        server_default=text("true")
    )

    bookings = relationship(
        "Booking",
        back_populates="train",
        passive_deletes="all"
    )


# User Table
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)

    role = Column(
        String,
        default="user",
        server_default="user",
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True,
        server_default=text("true"),
        nullable=False
    )

    bookings = relationship("Booking", back_populates="user")
    passengers = relationship("Passenger", back_populates="user")


# Passenger Table
class Passenger(Base):
    __tablename__ = "passengers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String, nullable=False)
    phone = Column(String, nullable=False)

    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    bookings = relationship("Booking", back_populates="passenger")
    user = relationship("User", back_populates="passengers")


# Booking Table
class Booking(Base):
    __tablename__ = "bookings"

    __table_args__ = (
        Index(
            "uq_confirmed_train_date_seat",
            "train_id",
            "journey_date",
            "seat_number",
            unique=True,
            postgresql_where=text("status = 'confirmed'")
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    pnr_number = Column(String, unique=True, nullable=True)

    train_id = Column(Integer, ForeignKey("trains.id"), nullable=False)
    passenger_id = Column(Integer, ForeignKey("passengers.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    journey_date = Column(Date, nullable=False)
    seat_number = Column(String, nullable=False)
    status = Column(String, default="confirmed")

    train = relationship("Train", back_populates="bookings")
    passenger = relationship("Passenger", back_populates="bookings")
    user = relationship("User", back_populates="bookings")

    payment = relationship(
        "Payment",
        back_populates="booking",
        uselist=False
    )

    refund = relationship(
        "Refund",
        back_populates="booking",
        uselist=False
    )


# Payment Table
class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)

    booking_id = Column(
        Integer,
        ForeignKey("bookings.id"),
        nullable=False
    )

    amount = Column(Integer, nullable=False)
    payment_method = Column(String, nullable=False)
    transaction_id = Column(String, unique=True, nullable=False)
    payment_status = Column(String, default="pending")

    booking = relationship("Booking", back_populates="payment")


# Refund Table
class Refund(Base):
    __tablename__ = "refunds"

    id = Column(Integer, primary_key=True, index=True)

    booking_id = Column(
        Integer,
        ForeignKey("bookings.id"),
        unique=True,
        nullable=False
    )

    refund_amount = Column(Integer, nullable=False)
    refund_status = Column(String, default="pending")
    refund_transaction_id = Column(String, unique=True, nullable=False)

    booking = relationship("Booking", back_populates="refund")
