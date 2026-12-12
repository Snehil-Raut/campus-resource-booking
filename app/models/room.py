from sqlalchemy import CheckConstraint, String, true
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Room(Base):
    __tablename__ = "rooms"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    location: Mapped[str] = mapped_column(String(100))
    capacity: Mapped[int] = mapped_column()
    description: Mapped[str | None] = mapped_column()
    is_active: Mapped[bool] = mapped_column(server_default=true())

    __table_args__ = (CheckConstraint("capacity > 0", name="check_capacity_positive"),)
