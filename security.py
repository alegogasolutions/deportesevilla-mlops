import secrets
import asyncio
import logging
import json

from concurrent.futures import ThreadPoolExecutor
from fastapi import Request

from collections import deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Security
from fastapi.security import APIKeyQuery

import config


api_key_query = APIKeyQuery(
    name="api_key",
    auto_error=False,
)

peticiones = deque()
lock = Lock()


def verificar_api_key(
    api_key: str | None = Security(api_key_query),
):
    if not config.API_KEY:
        raise HTTPException(
            status_code=503,
            detail="API Key no configurada.",
        )

    if not api_key or not secrets.compare_digest(
        api_key.encode("utf-8"),
        config.API_KEY.encode("utf-8"),
    ):
        raise HTTPException(
            status_code=401,
            detail="API Key ausente o incorrecta.",
        )

    return api_key


def verificar_rate_limit(
    api_key: str = Security(verificar_api_key),
):
    with lock:
        ahora = monotonic()

        while peticiones and ahora - peticiones[0] >= 60:
            peticiones.popleft()

        if len(peticiones) >= config.RATE_LIMIT_PER_MINUTE:
            raise HTTPException(
                status_code=429,
                detail="Limite de peticiones superado.",
                headers={"Retry-After": "60"},
            )

        peticiones.append(ahora)

    return api_key

logger = logging.getLogger("uvicorn.error")

executor = ThreadPoolExecutor(max_workers=1)
turno_activo = Lock()


async def ejecutar_con_timeout(funcion, *args):

    if not turno_activo.acquire(blocking=False):
        raise HTTPException(
            status_code=503,
            detail="Agente ocupado. Reintente mas tarde.",
        )

    try:
        futuro = executor.submit(funcion, *args)
    except Exception:
        turno_activo.release()
        raise

    futuro.add_done_callback(
        lambda _: turno_activo.release()
    )

    try:
        return await asyncio.wait_for(
            asyncio.shield(asyncio.wrap_future(futuro)),
            timeout=config.ASK_TIMEOUT_SECONDS,
        )

    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Tiempo maximo de ejecucion superado.",
        ) from None

def sanitizar_thread_id(valor):
    if not isinstance(valor, str):
        return None

    if len(valor) > 128:
        return "[identificador invalido]"

    if not all(
        caracter.isascii()
        and (caracter.isalnum() or caracter in "-_")
        for caracter in valor
    ):
        return "[identificador invalido]"

    return valor

async def registrar_peticion(request: Request, call_next):

    inicio = monotonic()
    ruta = request.url.path
    metodo = request.method
    thread_id = None
    status = 500

    protegida = (
        ruta in ("/ask", "/approve")
        or ruta.startswith("/threads/")
    )

    if protegida:
        if ruta.startswith("/threads/"):
            thread_id = ruta.split("/")[2]

        elif metodo == "POST":
            try:
                cuerpo = await request.json()
                if isinstance(cuerpo, dict):
                    thread_id = cuerpo.get("thread_id")
            except (ValueError, UnicodeError):
                pass

    try:
        respuesta = await call_next(request)
        status = respuesta.status_code
        return respuesta

    finally:
        if protegida:
            logger.info(
                json.dumps({
                    "method": metodo,
                    "path": (
                        "/threads/{thread_id}/messages"
                        if ruta.startswith("/threads/")
                        else ruta
                    ),
                    "thread_id": sanitizar_thread_id(thread_id),
                    "duration_ms": round(
                        (monotonic() - inicio) * 1000, 2
                    ),
                    "status": status,
                })
            )