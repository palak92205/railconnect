# IRCTC Railway Booking Backend 🚆

A Railway Reservation REST API built using Python, FastAPI, SQLAlchemy and PostgreSQL.

## Features
- User Signup and Login with JWT
- Train Search
- Passenger Management
- Ticket Booking and Cancellation
- Seat Availability and PNR Status
- Payment and Refund Management
- Admin Management

## Technologies
- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Uvicorn

## Run the Project
Install dependencies:
pip install -r requirements.txt

Start the server:
python -m uvicorn backend.main:app --reload

## API Documentation
http://127.0.0.1:8000/docs

Note: Payments and refunds are simulated; no real transactions are processed.
