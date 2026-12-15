from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

import config

from security import (
    verificar_rate_limit,
    ejecutar_con_timeout,
    registrar_peticion,
)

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


app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.middleware("http")(registrar_peticion)


servicio = AgentService()


RESPUESTAS_SEGURIDAD = {
    401: {"description": "API Key ausente o incorrecta"},
    429: {"description": "Limite de peticiones superado"},
    503: {"description": "Servicio no disponible"},
}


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


def procesar_ask(solicitud: AskIn):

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
    "/ask",
    response_model=AskOut,
    tags=["Agentes"],
    dependencies=[Depends(verificar_rate_limit)],
    responses={
        **RESPUESTAS_SEGURIDAD,
        409: {"description": "Revision pendiente"},
        504: {"description": "Tiempo maximo superado"},
    },
)
async def ask(solicitud: AskIn):

    return await ejecutar_con_timeout(
        procesar_ask,
        solicitud,
    )


def procesar_approve(solicitud: ApproveIn):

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


@app.post(
    "/approve",
    response_model=AskOut,
    tags=["Agentes"],
    dependencies=[Depends(verificar_rate_limit)],
    responses={
        **RESPUESTAS_SEGURIDAD,
        404: {"description": "Revision no encontrada"},
        409: {"description": "Decision conflictiva"},
        504: {"description": "Tiempo maximo superado"},
    },
)
async def approve(solicitud: ApproveIn):

    return await ejecutar_con_timeout(
        procesar_approve,
        solicitud,
    )


@app.get(
    "/threads/{thread_id}/messages",
    response_model=list[MessageOut],
    tags=["Conversaciones"],
    dependencies=[Depends(verificar_rate_limit)],
    responses=RESPUESTAS_SEGURIDAD,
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