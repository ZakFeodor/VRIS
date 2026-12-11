import hashlib
import hmac
import secrets

PBKDF2_ITERATIONS = 600_000


def encode_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt,
        PBKDF2_ITERATIONS
    )
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${salt.hex()}${password_hash.hex()}"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    if hashed_password.startswith("pbkdf2_sha256$"):
        try:
            algorithm, iterations, salt_hex, expected_hash = hashed_password.split("$", 3)
            iterations = int(iterations)
            if algorithm != "pbkdf2_sha256" or not 1 <= iterations <= 1_000_000:
                return False
            candidate_hash = hashlib.pbkdf2_hmac(
                "sha256",
                plain_password.encode(),
                bytes.fromhex(salt_hex),
                iterations
            ).hex()
        except (ValueError, TypeError):
            return False
        return hmac.compare_digest(candidate_hash, expected_hash)

    legacy_hash = hashlib.sha256(plain_password.encode()).hexdigest()
    return hmac.compare_digest(legacy_hash, hashed_password)