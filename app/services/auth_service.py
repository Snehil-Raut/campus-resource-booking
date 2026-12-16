from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, ForbiddenError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.user import UserCreate


def register_user_service(new_user: UserCreate, db: Session) -> User:
    statement = select(User).where(User.email == new_user.email)
    user_email = db.execute(statement).scalar_one_or_none()

    if user_email:
        raise ConflictError("Email used is already registered")

    # hash the password
    hashpassword = hash_password(new_user.password.get_secret_value())

    user = User(
        full_name=new_user.full_name, email=new_user.email, hashed_password=hashpassword
    )

    # The try/except only matters for the same email, sent twice, at the same time.
    db.add(user)
    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise ConflictError("Email used is already registered") from e

    db.refresh(user)
    return user


# Check email & password ->token
def login_user_service(email: str, password: str, db: Session) -> dict:
    statement = select(User).where(User.email == email)
    existing_user = db.execute(statement).scalar_one_or_none()

    if existing_user is None:
        raise UnauthorizedError("Invalid Creds")

    # check password when email is correct
    if not verify_password(password, existing_user.hashed_password):
        raise UnauthorizedError("Invalid Creds")

    if not existing_user.is_active:
        raise ForbiddenError("User account is inactive")

    # when user is valid create the token
    access_token = create_access_token({"sub": str(existing_user.id)})
    return {"access_token": access_token, "token_type": "bearer"}
