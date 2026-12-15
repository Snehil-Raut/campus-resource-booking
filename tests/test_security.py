from app.core.security import hash_password, verify_password


def test_verify_password_success():
    plain = "Password123"
    hashed = hash_password(plain)

    assert verify_password(plain, hashed) is True


def test_verify_password_failure():
    plain = "Password123"
    hashed = hash_password(plain)

    assert verify_password("WrongPassword", hashed) is False


def test_hash_password_uses_unique_salts():
    plain = "Password123"
    hash1 = hash_password(plain)
    hash2 = hash_password(plain)

    # Identical passwords must produce different hashes due to salting
    assert hash1 != hash2
    assert verify_password(plain, hash1) is True
    assert verify_password(plain, hash2) is True


def test_hash_password_creates_valid_hash():
    plain = "Password123!"
    hashed = hash_password(plain)

    assert hashed != plain
    assert hashed.startswith("$argon2")
