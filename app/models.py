from datetime import datetime, date
from sqlalchemy import String, ForeignKey, UniqueConstraint, Date, DateTime
from sqlalchemy.orm import mapped_column, Mapped, relationship

from app.database_logic import Base

class User(Base):
    __tablename__ = 'user'

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(10), default="user")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    sessions: Mapped[list["Session"]] = relationship("Session", back_populates="user", cascade="all, delete-orphan")
    habits: Mapped[list["Habit"]] = relationship("Habit", back_populates="user", cascade="all, delete-orphan")


class Session(Base):
    __tablename__ = 'session'

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="sessions")


class Category(Base):
    __tablename__ = 'category'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    description: Mapped[str] = mapped_column(String(200), default="")

    habits: Mapped[list["Habit"]] = relationship("Habit", back_populates="category")


class Habit(Base):
    __tablename__ = 'habit'

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(255), default="")
    target_days_per_week: Mapped[int] = mapped_column(default=7)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    user_id: Mapped[int] = mapped_column(ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    category_id: Mapped[int] = mapped_column(ForeignKey('category.id'), nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="habits")
    category: Mapped["Category"] = relationship("Category", back_populates="habits")
    checkins: Mapped[list["Checkin"]] = relationship("Checkin", back_populates="habit", cascade="all, delete-orphan")


class Checkin(Base):
    __tablename__ = 'checkin'

    id: Mapped[int] = mapped_column(primary_key=True)
    checkin_date: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    habit_id: Mapped[int] = mapped_column(ForeignKey('habit.id', ondelete='CASCADE'), nullable=False)

    habit: Mapped["Habit"] = relationship("Habit", back_populates="checkins")

    __table_args__ = (
        UniqueConstraint('checkin_date', 'habit_id', name='uq_checkin_habit_date'),
    )
