from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import UserCreate, UserResponse
from app.services.auth_service import register_user_service

# API Router
router = APIRouter(tags=["User Auth"])


@router.post(
    "/auth/register", status_code=status.HTTP_201_CREATED, response_model=UserResponse
)
def create_user(new_user: UserCreate, db: Session = Depends(get_db)):
    return register_user_service(new_user, db)
