import json
import time
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete
from sqlmodel import Session

import app as api
import config
import security

from src.agent import AgentService
from src.db import engine
from src.models import Conversation, Message, HumanReview


API_KEY_TEST = "clave-exclusiva-para-tests"

PREGUNTA = (
    "Calcula el presupuesto para alquilar una pista "
    "de pádel durante 2 horas con iluminación."
)


@pytest.fixture
def cliente(monkeypatch):

    monkeypatch.setattr(config, "API_KEY", API_KEY_TEST)
    monkeypatch.setattr(config, "RATE_LIMIT_PER_MINUTE", 100)
    monkeypatch.setattr(config, "ASK_TIMEOUT_SECONDS", 120)

    security.peticiones.clear()

    with TestClient(api.app) as client:
        yield client

    security.peticiones.clear()


@pytest.fixture
def hilos():

    identificadores = []

    def crear():
        identificador = f"test-api-{uuid4().hex}"
        identificadores.append(identificador)
        return identificador

    yield crear

    with Session(engine) as session:

        for identificador in identificadores:

            session.execute(
                delete(HumanReview).where(
                    HumanReview.thread_id == identificador
                )
            )


            session.execute(
                delete(Message).where(
                    Message.thread_id == identificador
                )
            )

            session.execute(
                delete(Conversation).where(
                    Conversation.thread_id == identificador
                )
            )

        session.commit()


def historial(cliente, thread_id):

    return cliente.get(
        f"/threads/{thread_id}/messages",
        params={"api_key": API_KEY_TEST},
    )


def preguntar(cliente, thread_id, auto_aprobar=True):

    return cliente.post(
        "/ask",
        params={"api_key": API_KEY_TEST},
        json={
            "pregunta": PREGUNTA,
            "thread_id": thread_id,
            "auto_aprobar": auto_aprobar,
        },
    )


def decidir(cliente, thread_id, aprobado):

    return cliente.post(
        "/approve",
        params={"api_key": API_KEY_TEST},
        json={
            "thread_id": thread_id,
            "aprobado": aprobado,
        },
    )


def test_health(cliente):

    respuesta = cliente.get("/health")

    assert respuesta.status_code == 200
    assert respuesta.json()["status"] == "ok"
    assert respuesta.json()["database"] == "connected"


def test_swagger_publico(cliente):

    assert cliente.get("/docs").status_code == 200
    assert cliente.get("/openapi.json").status_code == 200


def test_api_key_valida(cliente, hilos):

    respuesta = historial(cliente, hilos())

    assert respuesta.status_code == 200
    assert respuesta.json() == []


@pytest.mark.parametrize(
    "clave",
    [None, "clave-incorrecta"],
)
@pytest.mark.parametrize(
    "metodo,ruta",
    [
        ("POST", "/ask"),
        ("POST", "/approve"),
        ("GET", "/threads/test/messages"),
    ],
)
def test_api_key_invalida(cliente, clave, metodo, ruta):

    parametros = {} if clave is None else {"api_key": clave}

    datos = {
        "pregunta": PREGUNTA,
        "thread_id": "test",
        "auto_aprobar": True,
        "aprobado": True,
    }

    respuesta = cliente.request(
        metodo,
        ruta,
        params=parametros,
        json=datos if metodo == "POST" else None,
    )

    assert respuesta.status_code == 401


def test_api_key_no_configurada(cliente, monkeypatch, hilos):

    monkeypatch.setattr(config, "API_KEY", "")

    respuesta = historial(cliente, hilos())

    assert respuesta.status_code == 503


@pytest.mark.parametrize("pregunta", ["", "   "])
def test_pregunta_vacia(cliente, hilos, pregunta):

    respuesta = cliente.post(
        "/ask",
        params={"api_key": API_KEY_TEST},
        json={
            "pregunta": pregunta,
            "thread_id": hilos(),
            "auto_aprobar": True,
        },
    )

    assert respuesta.status_code == 422


def test_presupuesto_automatico(cliente, hilos):

    thread_id = hilos()

    respuesta = preguntar(cliente, thread_id)

    assert respuesta.status_code == 200

    datos = respuesta.json()

    assert datos["thread_id"] == thread_id
    assert datos["done"] is True
    assert datos["pendiente_hitl"] is False
    assert datos["error"] is None
    assert "16.00" in datos["respuesta"]

    mensajes = historial(cliente, thread_id).json()

    assert len(mensajes) == 2
    assert mensajes[0]["role"] == "user"
    assert mensajes[0]["content"] == PREGUNTA
    assert mensajes[1]["role"] == "assistant"
    assert mensajes[1]["content"] == datos["respuesta"]


def test_aprobacion_manual(cliente, hilos):

    thread_id = hilos()

    respuesta = preguntar(
        cliente,
        thread_id,
        auto_aprobar=False,
    )

    assert respuesta.status_code == 200

    propuesta = respuesta.json()

    assert propuesta["done"] is False
    assert propuesta["pendiente_hitl"] is True

    assert historial(cliente, thread_id).json() == []

    aprobacion = decidir(cliente, thread_id, True)

    assert aprobacion.status_code == 200
    assert aprobacion.json()["done"] is True
    assert aprobacion.json()["pendiente_hitl"] is False
    assert aprobacion.json()["respuesta"] == propuesta["respuesta"]

    mensajes = historial(cliente, thread_id).json()

    assert len(mensajes) == 2
    assert mensajes[1]["content"] == propuesta["respuesta"]

    assert decidir(cliente, thread_id, True).status_code == 404


def test_rechazo_manual(cliente, hilos):

    thread_id = hilos()

    respuesta = preguntar(
        cliente,
        thread_id,
        auto_aprobar=False,
    )

    assert respuesta.status_code == 200
    assert respuesta.json()["pendiente_hitl"] is True

    rechazo = decidir(cliente, thread_id, False)

    assert rechazo.status_code == 200
    assert rechazo.json()["done"] is True
    assert rechazo.json()["pendiente_hitl"] is False

    mensaje = (
        "La respuesta ha sido rechazada "
        "por el revisor humano."
    )

    assert rechazo.json()["respuesta"] == mensaje

    mensajes = historial(cliente, thread_id).json()

    assert len(mensajes) == 2
    assert mensajes[1]["content"] == mensaje


def test_revision_duplicada(cliente, hilos):

    thread_id = hilos()

    primera = preguntar(cliente, thread_id, False)

    assert primera.status_code == 200
    assert primera.json()["pendiente_hitl"] is True

    segunda = preguntar(cliente, thread_id, False)

    assert segunda.status_code == 409


def test_revision_inexistente(cliente, hilos):

    respuesta = decidir(cliente, hilos(), True)

    assert respuesta.status_code == 404


def test_aislamiento_conversaciones(cliente, hilos):

    hilo_a = hilos()
    hilo_b = hilos()

    assert preguntar(cliente, hilo_a).status_code == 200

    assert len(historial(cliente, hilo_a).json()) == 2
    assert historial(cliente, hilo_b).json() == []

    assert preguntar(cliente, hilo_b).status_code == 200

    assert len(historial(cliente, hilo_a).json()) == 2
    assert len(historial(cliente, hilo_b).json()) == 2


def test_persistencia(cliente, hilos, monkeypatch):

    thread_id = hilos()

    assert preguntar(cliente, thread_id).status_code == 200

    mensajes_antes = historial(cliente, thread_id).json()


    engine.dispose()

    mensajes_despues = historial(cliente, thread_id).json()

    assert len(mensajes_despues) == 2
    assert mensajes_antes == mensajes_despues


def test_rate_limit(cliente, hilos, monkeypatch):

    monkeypatch.setattr(config, "RATE_LIMIT_PER_MINUTE", 3)

    thread_id = hilos()

    for _ in range(3):

        assert historial(cliente, thread_id).status_code == 200

    respuesta = historial(cliente, thread_id)

    assert respuesta.status_code == 429
    assert respuesta.headers["Retry-After"] == "60"


def test_timeout(cliente, hilos, monkeypatch):

    monkeypatch.setattr(config, "ASK_TIMEOUT_SECONDS", 0.01)

    def operacion_lenta(solicitud):
        time.sleep(0.2)

    monkeypatch.setattr(
        api,
        "procesar_ask",
        operacion_lenta,
    )

    try:
        respuesta = preguntar(cliente, hilos())

        assert respuesta.status_code == 504

    finally:
        # Esperar a que termine el trabajador simulado.
        security.executor.submit(lambda: None).result(timeout=5)


def test_health_db_no_disponible(cliente, monkeypatch):

    monkeypatch.setattr(
        api,
        "comprobar_db",
        lambda: False,
    )

    assert cliente.get("/health").status_code == 503


def test_logs_sin_api_key(cliente, hilos, caplog):

    thread_id = hilos()

    with caplog.at_level("INFO", logger="uvicorn.error"):

        respuesta = historial(cliente, thread_id)

    assert respuesta.status_code == 200

    registros = [
        registro.getMessage()
        for registro in caplog.records
        if registro.name == "uvicorn.error"
    ]

    assert len(registros) == 1
    assert API_KEY_TEST not in registros[0]

    datos = json.loads(registros[0])

    assert datos["method"] == "GET"
    assert datos["path"] == "/threads/{thread_id}/messages"
    assert datos["thread_id"] == thread_id
    assert datos["status"] == 200
    assert datos["duration_ms"] >= 0


@pytest.mark.parametrize("aprobado", [True, False])
def test_recuperacion_hitl(cliente, hilos, monkeypatch, aprobado):
    from src.agent import AgentServicePersistente
    from src.checkpoints import abrir_checkpointer

    thread_id = hilos()

    respuesta = preguntar(cliente, thread_id, False)

    assert respuesta.status_code == 200
    assert respuesta.json()["pendiente_hitl"] is True

    with abrir_checkpointer() as checkpointer:

        with monkeypatch.context() as contexto:

            contexto.setattr(
                api,
                "servicio",
                AgentServicePersistente(checkpointer)
            )

            resultado = decidir(
                cliente,
                thread_id,
                aprobado
            )

            assert resultado.status_code == 200
            assert resultado.json()["done"] is True
            assert resultado.json()["pendiente_hitl"] is False

            if aprobado:
                assert (
                    resultado.json()["respuesta"]
                    == respuesta.json()["respuesta"]
                )
            else:
                assert "rechazada" in resultado.json()["respuesta"]

            assert len(historial(cliente, thread_id).json()) == 2

            assert decidir(
                cliente,
                thread_id,
                aprobado
            ).status_code == 404

            assert len(historial(cliente, thread_id).json()) == 2
