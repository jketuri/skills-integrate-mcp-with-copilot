import base64
import hashlib
import hmac
import secrets


PASSWORD_ITERATIONS = 310_000
MIN_PASSWORD_ITERATIONS = 100_000
MAX_PASSWORD_ITERATIONS = 2_000_000


def hash_password(password: str) -> dict[str, str | int]:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS
    )
    return {
        "salt": base64.b64encode(salt).decode("ascii"),
        "password_hash": base64.b64encode(password_hash).decode("ascii"),
        "iterations": PASSWORD_ITERATIONS,
    }


def verify_password(password: str, account: dict[str, object]) -> bool:
    try:
        salt = base64.b64decode(account["salt"], validate=True)
        expected_hash = base64.b64decode(account["password_hash"], validate=True)
        iterations = int(account["iterations"])
    except (KeyError, TypeError, ValueError):
        return False

    if not MIN_PASSWORD_ITERATIONS <= iterations <= MAX_PASSWORD_ITERATIONS:
        return False

    actual_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations
    )
    return hmac.compare_digest(actual_hash, expected_hash)
