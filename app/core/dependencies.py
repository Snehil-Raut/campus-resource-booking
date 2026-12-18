from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenError, UnauthorizedError
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    payload = decode_access_token(token)
    user_id = int(payload.get("sub"))

    statement = select(User).where(User.id == user_id)
    existing_user = db.execute(statement).scalar_one_or_none()

    if existing_user is None:
        raise UnauthorizedError("Could not validate credentials")

    if not existing_user.is_active:
        raise ForbiddenError("User account is inactive")

    return existing_user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin":
        raise ForbiddenError("Admin rights required")

    return user
