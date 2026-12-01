# RailConnect – Railway Booking Backend 🚆

A Railway Reservation REST API built using **Python, FastAPI, SQLAlchemy and PostgreSQL**.

RailConnect is a backend project that simulates a railway ticket booking platform. It allows passengers to register, search trains, book tickets, receive PNR numbers and cancel bookings. Administrators can manage trains and railway operations.

## ✨ Features

### 1. User Authentication
- User registration and login.
- Password hashing using bcrypt.
- JWT-based authentication.
- User profile management.
- Logout with token revocation.
- Forgot password and reset password with expiring, single-use tokens.

### 2. Admin Management
- Admin-only train management.
- Add and update trains.
- Activate and deactivate trains.
- Manage train details, timings and ticket fares.
- Protected administrative APIs.

### 3. Train Search
- Search trains by source and destination.
- Search by train number and train name.
- Search using journey date.
- View train timings and ticket fares.
- Check booked and available seats.

### 4. Ticket Booking
- Book tickets for selected trains.
- Generate unique PNR numbers.
- View booking history.
- Check PNR status.
- Cancel eligible bookings.
- Update seat availability after booking and cancellation.
- Prevent duplicate confirmed bookings for the same seat.

### 5. Payment and Refund
- Simulated payment processing.
- Payment status management.
- Refund management.
- No real financial transactions are processed.

### 6. Database and Security
- PostgreSQL database integration.
- SQLAlchemy ORM.
- Input validation and useful API error responses.
- User-specific booking access.
- Admin authorization for protected operations.

## 🛠️ Technologies Used

- Python 3.11+
- FastAPI
- PostgreSQL
- SQLAlchemy
- Uvicorn
- Pydantic
- JWT (python-jose)
- bcrypt
- pytest

## 📁 Project Structure

```text
IRCTC/
├── backend/
│   ├── database/
│   ├── main.py
│   ├── auth_routes.py
│   ├── train_routes.py
│   ├── booking_routes.py
│   ├── passenger_routes.py
│   ├── payment_routes.py
│   └── refund_routes.py
├── tests/
├── screenshots/
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/palak92205/railconnect.git
cd railconnect
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the database

- Install and start PostgreSQL.
- Create a PostgreSQL database.
- Configure the database connection and application secrets using your local environment configuration.
- Never upload `.env` or secret keys to GitHub.

### 5. Run the application

```bash
python -m uvicorn backend.main:app --reload
```

Server URL: `http://127.0.0.1:8000`

## 📖 API Documentation

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## 🔑 Important API Modules

| Module | Functionality |
|---|---|
| `/auth` | Signup, login, logout and password recovery |
| `/trains` | Train listing, search and administration |
| `/passengers` | Passenger management |
| `/bookings` | Ticket booking, PNR, history and cancellation |
| `/payments` | Simulated payment management |
| `/refunds` | Refund management |

Refer to Swagger UI for exact endpoint paths, request parameters and response formats.

## 🧪 Running Tests

```bash
pytest -v
```

Tests cover important API functionality and validation scenarios.

## 📸 Application Screenshots

Screenshots from the running application will be added here.

| Functionality | Screenshot |
|---|---|
| User Signup and Login | `screenshots/01-signup-login.png` |
| Failed Login / Unauthorized Access | `screenshots/02-auth-failure.png` |
| Forgot and Reset Password | `screenshots/03-password-reset.png` |
| Admin Adds a Train | `screenshots/04-admin-add-train.png` |
| Train Search and Seat Availability | `screenshots/05-train-search.png` |
| Ticket Booking and PNR | `screenshots/06-ticket-booking.png` |
| Booking History and Cancellation | `screenshots/07-cancellation.png` |
| Successful Test Execution | `screenshots/08-tests.png` |

## 🔒 Security Notes

- Passwords are stored as hashes, not plain text.
- JWT authentication protects private APIs.
- Administrative operations require authorization.
- Environment variables are used for sensitive configuration.
- Never commit passwords, tokens or secret keys.

## 💳 Payment Disclaimer

Payments and refunds are simulated for demonstration purposes. This project does not connect to the real IRCTC platform or process actual financial transactions.

## 👩‍💻 Author

**Palak**

GitHub: https://github.com/palak92205

## 📄 License

This project is developed for educational and demonstration purposes.