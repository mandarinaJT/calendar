from sqlalchemy import String, Text, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base
from datetime import datetime
from sqlalchemy import DateTime

class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)

    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    location: Mapped[str | None] = mapped_column(String(255), nullable=True)

    start_at: Mapped[str] = mapped_column(DateTime)
    end_at: Mapped[str] = mapped_column(DateTime)

    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True
    )

    recurrence_type: Mapped[str] = mapped_column(
        String(20), default="none"
    )

    recurrence_interval: Mapped[int] = mapped_column(
        Integer, default=1
    )

    recurrence_until: Mapped[str | None] = mapped_column(
        String(10), nullable=True
    )

    category = relationship("Category", back_populates="events")