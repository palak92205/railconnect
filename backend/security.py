
from datetime import datetime, timedelta, timezone
import uuid
import bcrypt

from jose import jwt, JWTError
from pwdlib import PasswordHash


# Legacy Argon2 support for existing users
legacy_password_hash = PasswordHash.recommended()


# Hash new passwords using bcrypt
def hash_password(password: str):
    password_bytes = password.encode("utf-8")

    hashed = bcrypt.hashpw(
        password_bytes,
        bcrypt.gensalt()
    )

    return hashed.decode("utf-8")


# Verify bcrypt and old Argon2 passwords
def verify_password(plain_password: str, hashed_password: str):

    if hashed_password.startswith(("$2a$", "$2b$", "$2y$")):
        try:
            return bcrypt.checkpw(
                plain_password.encode("utf-8"),
                hashed_password.encode("utf-8")
            )
        except (ValueError, TypeError):
            return False

    try:
        return legacy_password_hash.verify(
            plain_password,
            hashed_password
        )
    except Exception:
        return False


# JWT Configuration
# Keep the existing secret key unchanged
SECRET_KEY = "change-this-to-a-long-random-secret-key"

ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 30


# Create JWT Access Token
def create_access_token(user_id: int):

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    token_id = str(uuid.uuid4())

    payload = {
        "sub": str(user_id),
        "jti": token_id,
        "exp": expire
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


# Decode JWT Token
def decode_access_token(token: str):

    try:
        return jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

    except JWTError:
        return None


# Verify JWT Token
def verify_access_token(token: str):

    payload = decode_access_token(token)

    if payload is None:
        return None

    user_id = payload.get("sub")

    if user_id is None:
        return None

    try:
        return int(user_id)

    except ValueError:
        return None
