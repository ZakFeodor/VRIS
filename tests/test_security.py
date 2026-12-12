import hashlib

from app.security import encode_password, verify_password

def test_password_hashing_and_verification():
    """Проверяет создание и проверку хеша пароля.
    """
    raw = "secret123"
    hashed = encode_password(raw)

    assert hashed != raw
    assert verify_password(raw, hashed) is True
    assert verify_password("wrong_password", hashed) is False
    assert hashed == hashlib.sha256(raw.encode()).hexdigest()


def test_password_hashing_uses_a_unique_salt():
    """Проверяет, что разные пароли получают разные хеши.
    """
    assert encode_password("secret123") != encode_password("different123")


def test_legacy_sha256_passwords():
    """Проверяет поддержку проверки старых SHA 256 хешей.
    """
    legacy_hash = hashlib.sha256("secret123".encode()).hexdigest()

    assert verify_password("secret123", legacy_hash) is True
    assert verify_password("wrong_password", legacy_hash) is False


