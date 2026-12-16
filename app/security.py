"""Password hashing using only the Python standard library."""
import hashlib
import hmac
import os


def _hash(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000).hex()


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    return salt.hex() + "$" + _hash(password, salt)


def verify_password(password: str, stored: str) -> bool:
    salt_hex, hash_hex = stored.split("$")
    return hmac.compare_digest(_hash(password, bytes.fromhex(salt_hex)), hash_hex)
