from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from sqlalchemy.exc import SQLAlchemyError

from schemas import AskIn, AskOut, ApproveIn, MessageOut
from src.agent import (
    AgentService,
    RevisionPendienteError,
    RevisionNoEncontradaError,
    DecisionConflictivaError,
)
from src.db import (
    inicializar_db,
    comprobar_db,
    asegurar_conversacion,
    guardar_turno,
    obtener_mensajes,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    inicializar_db()
    yield


app = FastAPI(
    title="DeporteSevilla AI API",
    description=(
        "API REST del sistema multiagente de información "
        "deportiva municipal de Sevilla."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

servicio = AgentService()


@app.get("/health", tags=["Sistema"])
def health():
    if not comprobar_db():
        raise HTTPException(
            status_code=503,
            detail="PostgreSQL no disponible.",
        )

    return {
        "status": "ok",
        "service": "DeporteSevilla AI",
        "database": "connected",
    }


@app.post(
    "/ask",
    response_model=AskOut,
    tags=["Agentes"],
    responses={
        409: {"description": "Revision pendiente"},
        503: {"description": "Base de datos no disponible"},
    },
)
def ask(solicitud: AskIn):
    try:
        with servicio.lock:
            asegurar_conversacion(solicitud.thread_id)

            resultado = servicio.ask(solicitud)

            if resultado.done:
                guardar_turno(
                    solicitud.thread_id,
                    solicitud.pregunta,
                    resultado.respuesta,
                )

            return resultado

    except RevisionPendienteError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Error de persistencia.",
        ) from None


@app.post(
    "/approve",
    response_model=AskOut,
    tags=["Agentes"],
    responses={
        404: {"description": "Revision no encontrada"},
        409: {"description": "Decision conflictiva"},
        503: {"description": "Base de datos no disponible"},
    },
)
def approve(solicitud: ApproveIn):
    try:
        with servicio.lock:
            pendiente = servicio.pendientes.get(
                solicitud.thread_id
            )

            if pendiente is None:
                raise RevisionNoEncontradaError(
                    "No existe una revision pendiente."
                )

            pregunta = pendiente["pregunta"]

            resultado = servicio.approve(solicitud)

            if resultado.done:
                guardar_turno(
                    solicitud.thread_id,
                    pregunta,
                    resultado.respuesta,
                )

                servicio.confirmar_persistencia(
                    solicitud.thread_id
                )

            return resultado

    except RevisionNoEncontradaError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    except DecisionConflictivaError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        ) from error

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail=(
                "Error de persistencia. "
                "Reintente la misma decision."
            ),
        ) from None


@app.get(
    "/threads/{thread_id}/messages",
    response_model=list[MessageOut],
    tags=["Conversaciones"],
)
def historial(thread_id: str):
    try:
        mensajes = obtener_mensajes(thread_id)

        return [
            MessageOut(
                role=mensaje.role,
                content=mensaje.content,
                created_at=mensaje.created_at,
            )
            for mensaje in mensajes
        ]

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Error al recuperar el historial.",
        ) from None