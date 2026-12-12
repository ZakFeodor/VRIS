import hashlib
import hmac


def encode_password(password: str) -> str:
    """Создает SHA 256 хеш пароля.

    Args:
        password: Пароль в открытом виде

    Returns:
        Хеш пароля в шестнадцатеричном формате
    """
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Сравнивает пароль с сохраненным хешем

    Args:
        plain_password: Пароль в открытом виде
        hashed_password: Сохраненный хеш пароля

    Returns:
        True, если пароль соответствует хешу, иначе False
    """
    password_hash = hashlib.sha256(plain_password.encode()).hexdigest()
    return hmac.compare_digest(password_hash, hashed_password)