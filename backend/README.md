# 🚆 IRCTC – Railway Booking Backend

A Railway Reservation Backend API built using **Python, FastAPI, SQLAlchemy, and PostgreSQL**.

## 📌 Project Overview

IRCTC Railway Booking Backend is a REST API application that simulates railway ticket reservation operations. It provides user authentication, train search, passenger management, ticket booking, PNR status, payment, refund, and admin management.

## ✨ Features

- User Signup and Login
- JWT Authentication
- Role-based Admin Access
- Train Search
- Passenger Management
- Railway Ticket Booking
- Seat Availability
- PNR Status Checking
- Ticket Cancellation
- Payment Management
- Refund Management
- Admin User Management
- Booking Management

## 🛠️ Technologies Used

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- JWT Authentication
- Uvicorn
- Swagger UI

## 📂 Project Structure

```text
IRCTC/
│
├── backend/
│   ├── database/
│   ├── main.py
│   ├── auth_routes.py
│   ├── train_routes.py
│   ├── passenger_routes.py
│   ├── booking_routes.py
│   ├── payment_routes.py
│   ├── refund_routes.py
│   └── admin_routes.py
│
├── venv/
├── .env
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd IRCTC
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

### 3. Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install fastapi uvicorn sqlalchemy "psycopg[binary]" python-jose pwdlib
```

### 5. Configure Database

Install PostgreSQL and create a database.

Configure your database connection in the environment configuration used by the application.

Never upload database passwords, JWT secrets, or other private credentials to GitHub.

### 6. Run the Application

```bash
python -m uvicorn backend.main:app --reload
```

## 📖 API Documentation

After starting the server, open:

**Swagger UI:**

http://127.0.0.1:8000/docs

**ReDoc:**

http://127.0.0.1:8000/redoc

## 🔐 Authentication

The application uses JWT-based authentication.

Users must log in to access protected endpoints. Admin operations require admin privileges.

## 💳 Payment and Refund

The project includes simulated payment and refund status management. It does not currently process real financial transactions through a payment gateway.

## 🧪 Testing

API endpoints have been tested using Swagger UI, including:

- Authentication
- Train search
- Passenger ownership
- Ticket booking and cancellation
- Seat availability
- PNR checking
- Payment and refund operations
- Admin operations

## 👩‍💻 Project Status

Core backend modules implemented and tested.

## 📌 Future Enhancements

- Frontend integration
- Real payment gateway integration
- Email and SMS notifications
- Railway live data integration
- Deployment to cloud hosting

---

**Developed as a Railway Reservation Backend Project.** 🚆