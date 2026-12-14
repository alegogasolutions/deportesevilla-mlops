import os

from dotenv import load_dotenv
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert
from sqlmodel import SQLModel, Session, create_engine, select

from src.models import Conversation, Message


load_dotenv()


DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL no configurada.")


# Compatibilidad con PostgreSQL de Render
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://",
        "postgresql://",
        1,
    )


engine = create_engine(
    DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    connect_args={"connect_timeout": 5},
)


def inicializar_db():
    SQLModel.metadata.create_all(engine)


def comprobar_db() -> bool:
    try:
        with engine.connect() as conexion:
            conexion.execute(text("SELECT 1"))

        return True

    except Exception:
        return False


def asegurar_conversacion(thread_id: str):
    with Session(engine) as session:
        sentencia = insert(Conversation).values(
            thread_id=thread_id
        ).on_conflict_do_nothing(
            index_elements=["thread_id"]
        )

        session.execute(sentencia)
        session.commit()


def guardar_turno(
    thread_id: str,
    pregunta: str,
    respuesta: str,
):
    with Session(engine) as session:

        sentencia = insert(Conversation).values(
            thread_id=thread_id
        ).on_conflict_do_nothing(
            index_elements=["thread_id"]
        )

        session.execute(sentencia)

        mensaje_usuario = Message(
            thread_id=thread_id,
            role="user",
            content=pregunta,
        )

        mensaje_asistente = Message(
            thread_id=thread_id,
            role="assistant",
            content=respuesta,
        )

        session.add(mensaje_usuario)
        session.add(mensaje_asistente)

        session.commit()


def obtener_mensajes(thread_id: str) -> list[Message]:
    with Session(engine) as session:

        consulta = (
            select(Message)
            .where(Message.thread_id == thread_id)
            .order_by(Message.created_at, Message.id)
        )

        return list(session.exec(consulta).all())