# app/core/security.py
import os
from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
from dotenv import load_dotenv

load_dotenv()

# Use bcrypt for now (assignment). Argon2 option shown below if you prefer.
PWD_CTX = CryptContext(schemes=["bcrypt"], deprecated="auto")

JWT_SECRET = os.getenv("JWT_SECRET", "change-me")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRES_MINUTES = int(os.getenv("JWT_EXPIRES_MINUTES", "120"))

# bcrypt only uses the first 72 bytes of the password; passlib forces you to handle this.
BCRYPT_MAX_BYTES = 72

def _truncate_to_bcrypt_limit(password: str) -> str:
    """
    Truncate the UTF-8 bytes of the password to BCRYPT_MAX_BYTES and decode back.
    This avoids ValueError from passlib/bcrypt when given longer passwords.
    """
    if password is None:
        return password
    # encode -> truncate bytes -> decode safely (ignore partial char)
    pw_bytes = password.encode("utf-8")
    if len(pw_bytes) <= BCRYPT_MAX_BYTES:
        return password
    truncated = pw_bytes[:BCRYPT_MAX_BYTES].decode("utf-8", errors="ignore")
    return truncated

def hash_password(password: str) -> str:
    pw = _truncate_to_bcrypt_limit(password)
    return PWD_CTX.hash(pw)

def verify_password(plain: str, hashed: str) -> bool:
    plain_trunc = _truncate_to_bcrypt_limit(plain)
    return PWD_CTX.verify(plain_trunc, hashed)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    now = datetime.utcnow()
    if expires_delta:
        expire = now + expires_delta
    else:
        expire = now + timedelta(minutes=JWT_EXPIRES_MINUTES)
    to_encode.update({"exp": expire, "iat": now})
    return jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
