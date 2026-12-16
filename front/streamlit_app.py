import os
from uuid import uuid4

import requests
import streamlit as st
from dotenv import load_dotenv


load_dotenv()

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

API_KEY = os.getenv("API_KEY", "")
TIMEOUT = float(os.getenv("ASK_TIMEOUT_SECONDS", "120")) + 15


st.set_page_config(
    page_title="DeporteSevilla AI",
    page_icon="🏟️",
    layout="centered",
)


class ErrorAPI(Exception):
    pass


def llamar_api(metodo, ruta, datos=None, protegida=True):

    parametros = {"api_key": API_KEY} if protegida else {}

    try:
        respuesta = requests.request(
            method=metodo,
            url=f"{API_BASE_URL}{ruta}",
            params=parametros,
            json=datos,
            timeout=TIMEOUT if metodo == "POST" else 10,
        )

    except requests.exceptions.Timeout:
        raise ErrorAPI(
            "Se ha superado el tiempo de espera."
        ) from None

    except requests.exceptions.RequestException:
        raise ErrorAPI(
            "No se ha podido conectar con la API."
        ) from None

    errores = {
        401: "API Key ausente o incorrecta.",
        404: "No existe una revisión pendiente.",
        409: "Existe un conflicto con la revisión pendiente.",
        422: "Los datos enviados no son válidos.",
        429: "Límite de peticiones superado. Espera un minuto.",
        500: "Error interno del servidor.",
        503: "Servicio temporalmente no disponible.",
        504: "El agente ha superado el tiempo máximo.",
    }

    if not respuesta.ok:
        raise ErrorAPI(
            errores.get(
                respuesta.status_code,
                f"Error HTTP {respuesta.status_code}.",
            )
        )

    try:
        return respuesta.json()
    except ValueError:
        raise ErrorAPI(
            "La API ha devuelto una respuesta no válida."
        ) from None


if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid4())

if "pendiente" not in st.session_state:
    st.session_state.pendiente = None

if "aviso" not in st.session_state:
    st.session_state.aviso = None


st.title("🏟️ DeporteSevilla AI")

st.caption(
    "Asistente inteligente de información deportiva "
    "municipal de Sevilla."
)


with st.sidebar:

    st.header("Configuración")

    st.caption("Servidor FastAPI")
    st.code(API_BASE_URL, language=None)

    try:
        salud = llamar_api(
            "GET",
            "/health",
            protegida=False,
        )

        conectado = (
            salud.get("status") == "ok"
            and salud.get("database") == "connected"
        )

    except ErrorAPI:
        conectado = False

    if conectado:
        st.success("API y PostgreSQL conectados")
    else:
        st.error("API no disponible")

    if not API_KEY:
        st.error("API Key no configurada")

    st.divider()

    auto_aprobar = st.toggle(
        "Aprobación automática",
        value=True,
        disabled=st.session_state.pendiente is not None,
    )

    st.caption(
        "Desactiva esta opción para revisar las "
        "respuestas antes de aprobarlas."
    )

    st.divider()

    st.caption("Identificador de conversación")

    st.code(
        st.session_state.thread_id,
        language=None,
    )

    if st.button(
        "Nueva conversación",
        use_container_width=True,
        disabled=st.session_state.pendiente is not None,
    ):
        st.session_state.thread_id = str(uuid4())
        st.session_state.pendiente = None
        st.session_state.aviso = None
        st.rerun()

    st.button(
        "Actualizar historial",
        use_container_width=True,
    )


if st.session_state.aviso:
    st.warning(st.session_state.aviso)
    st.session_state.aviso = None


historial_disponible = False

if conectado and API_KEY:

    try:
        mensajes = llamar_api(
            "GET",
            f"/threads/{st.session_state.thread_id}/messages",
        )

        historial_disponible = True

        for mensaje in mensajes:

            with st.chat_message(mensaje["role"]):
                st.markdown(mensaje["content"])

    except ErrorAPI as error:
        st.error(str(error))


pendiente = st.session_state.pendiente

if pendiente is not None:

    with st.chat_message("user"):
        st.markdown(pendiente["pregunta"])

    with st.chat_message("assistant"):

        st.warning("Respuesta pendiente de revisión humana")

        st.markdown(pendiente["respuesta"])

        columna1, columna2 = st.columns(2)

        aprobar = columna1.button(
            "Aprobar",
            type="primary",
            use_container_width=True,
            disabled=not conectado,
        )

        rechazar = columna2.button(
            "Rechazar",
            use_container_width=True,
            disabled=not conectado,
        )

        if aprobar or rechazar:

            try:
                with st.spinner("Procesando revisión..."):

                    resultado = llamar_api(
                        "POST",
                        "/approve",
                        {
                            "thread_id": st.session_state.thread_id,
                            "aprobado": aprobar,
                        },
                    )

                if resultado.get("done"):

                    st.session_state.pendiente = None

                    if resultado.get("error"):
                        st.session_state.aviso = (
                            resultado["error"]
                        )

                elif resultado.get("pendiente_hitl"):

                    st.session_state.pendiente["respuesta"] = (
                        resultado["respuesta"]
                    )

                st.rerun()

            except ErrorAPI as error:
                st.error(str(error))


pregunta = st.chat_input(
    "Pregunta sobre instalaciones, normativa o tarifas...",
    disabled=(
        not conectado
        or not API_KEY
        or not historial_disponible
        or st.session_state.pendiente is not None
    ),
)


if pregunta and pregunta.strip():

    with st.chat_message("user"):
        st.markdown(pregunta)

    try:
        with st.spinner("Consultando agentes especializados..."):

            resultado = llamar_api(
                "POST",
                "/ask",
                {
                    "pregunta": pregunta.strip(),
                    "thread_id": st.session_state.thread_id,
                    "auto_aprobar": auto_aprobar,
                },
            )

        if resultado.get("pendiente_hitl"):

            st.session_state.pendiente = {
                "pregunta": pregunta.strip(),
                "respuesta": resultado["respuesta"],
            }

        elif resultado.get("error"):

            st.session_state.aviso = resultado["error"]

        st.rerun()

    except ErrorAPI as error:
        st.error(str(error))