
from fastapi import FastAPI

from backend.database.db import Base, engine
from backend.database.auth_models import PasswordResetToken, RevokedToken

from backend.train_routes import router as train_router
from backend.passenger_routes import router as passenger_router
from backend.booking_routes import router as booking_router
from backend.auth_routes import router as auth_router
from backend.payment_routes import router as payment_router
from backend.refund_routes import router as refund_router
from backend.dashboard_routes import router as dashboard_router
from backend.admin_routes import router as admin_router


# Create Database Tables
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="IRCTC Railway Booking API",
    description="A Railway Ticket Booking Backend System",
    version="1.0.0",
    swagger_ui_parameters={"persistAuthorization": True}
)


@app.get("/")
def home():
    return {
        "message": "Welcome to IRCTC Railway Booking System"
    }


# Register API Routers
app.include_router(train_router)
app.include_router(passenger_router)
app.include_router(booking_router)
app.include_router(auth_router)
app.include_router(payment_router)
app.include_router(refund_router)
app.include_router(dashboard_router)
app.include_router(admin_router)
