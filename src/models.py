from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Column, DateTime, Text
from sqlmodel import Field, SQLModel


def fecha_utc():
    return datetime.now(timezone.utc)


class Conversation(SQLModel, table=True):
    __tablename__ = "conversations"

    thread_id: str = Field(primary_key=True)

    created_at: datetime = Field(
        default_factory=fecha_utc,
        sa_type=DateTime(timezone=True),
    )


class Message(SQLModel, table=True):
    __tablename__ = "messages"

    id: Optional[int] = Field(
        default=None,
        primary_key=True,
    )

    thread_id: str = Field(
        foreign_key="conversations.thread_id",
        index=True,
    )

    role: str

    content: str = Field(
        sa_column=Column(Text, nullable=False),
    )

    created_at: datetime = Field(
        default_factory=fecha_utc,
        sa_type=DateTime(timezone=True),
    )