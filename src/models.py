from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    Index,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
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


class HumanReview(SQLModel, table=True):
    """Registro persistente de una ejecucion y su revision humana."""

    __tablename__ = "human_reviews"

    __table_args__ = (
        CheckConstraint(
            "estado IN ("
            "'ejecutando', "
            "'pendiente', "
            "'decidida', "
            "'resuelta', "
            "'finalizada', "
            "'fallida'"
            ")",
            name="ck_human_reviews_estado",
        ),
        Index(
            "uq_human_reviews_thread_activo",
            "thread_id",
            unique=True,
            postgresql_where=text(
                "estado NOT IN ('finalizada', 'fallida')"
            ),
        ),
    )

    id: str = Field(
        default_factory=lambda: str(uuid4()),
        primary_key=True,
    )

    thread_id: str = Field(
        foreign_key="conversations.thread_id",
        index=True,
    )

    graph_thread_id: str = Field(
        unique=True,
        nullable=False,
    )

    pregunta: str = Field(
        sa_column=Column(Text, nullable=False),
    )

    auto_aprobar: bool = Field(default=True)

    estado: str = Field(
        default="ejecutando",
        index=True,
    )

    decision: Optional[bool] = Field(
        default=None,
    )

    resultado_final: Optional[dict] = Field(
        default=None,
        sa_column=Column(JSONB, nullable=True),
    )

    created_at: datetime = Field(
        default_factory=fecha_utc,
        sa_type=DateTime(timezone=True),
    )

    updated_at: datetime = Field(
        default_factory=fecha_utc,
        sa_type=DateTime(timezone=True),
    )