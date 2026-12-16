import os

from dotenv import load_dotenv
from sqlalchemy import text
from sqlalchemy.dialects.postgresql import insert
from sqlmodel import SQLModel, Session, create_engine, select

from src.models import Conversation, Message, HumanReview, fecha_utc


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

def obtener_revision_activa(thread_id: str):
    with Session(engine) as session:
        consulta = select(HumanReview).where(
            HumanReview.thread_id == thread_id,
            HumanReview.estado.not_in(
                ["finalizada", "fallida"]
            ),
        )

        return session.exec(consulta).first()


def crear_revision(
    thread_id,
    graph_thread_id,
    pregunta,
    auto_aprobar,
):
    with Session(engine) as session:

        sentencia = insert(Conversation).values(
            thread_id=thread_id
        ).on_conflict_do_nothing(
            index_elements=["thread_id"]
        )

        session.execute(sentencia)

        revision = HumanReview(
            thread_id=thread_id,
            graph_thread_id=graph_thread_id,
            pregunta=pregunta,
            auto_aprobar=auto_aprobar,
        )

        session.add(revision)
        session.commit()
        session.refresh(revision)

        return revision


def actualizar_revision(revision_id, **cambios):
    with Session(engine) as session:

        revision = session.get(
            HumanReview,
            revision_id
        )

        if revision is None:
            raise RuntimeError("Revision no encontrada.")

        for campo, valor in cambios.items():
            setattr(revision, campo, valor)

        revision.updated_at = fecha_utc()

        session.add(revision)
        session.commit()
        session.refresh(revision)

        return revision


def finalizar_revision(revision_id, resultado):
    with Session(engine) as session:

        consulta = (
            select(HumanReview)
            .where(HumanReview.id == revision_id)
            .with_for_update()
        )

        revision = session.exec(consulta).one()

        if revision.estado == "finalizada":
            return

        session.add(Message(
            thread_id=revision.thread_id,
            role="user",
            content=revision.pregunta,
        ))

        session.add(Message(
            thread_id=revision.thread_id,
            role="assistant",
            content=resultado["respuesta"],
        ))

        revision.resultado_final = resultado
        revision.estado = "finalizada"
        revision.updated_at = fecha_utc()

        session.add(revision)
        session.commit()
