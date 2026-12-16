from typing import Annotated

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import TokenResponse, UserCreate, UserResponse
from app.services.auth_service import login_user_service, register_user_service

# API Router
router = APIRouter(tags=["User Auth"])


@router.post(
    "/auth/register", status_code=status.HTTP_201_CREATED, response_model=UserResponse
)
def create_user(new_user: UserCreate, db: Session = Depends(get_db)):
    return register_user_service(new_user, db)


@router.post("/auth/login", response_model=TokenResponse)
def user_login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Session = Depends(get_db),
):
    return login_user_service(form_data.username, form_data.password, db)
