
import streamlit as st

from uuid import uuid4
from pathlib import Path

from langgraph.types import Command

from src.graph import crear_grafo


# Configuración de Streamlit
st.set_page_config(
    page_title="DeporteSevilla AI",
    page_icon="🏟️",
    layout="centered"
)

st.title("🏟️ DeporteSevilla AI")

st.write(
    "Asistente multiagente para consultar información "
    "deportiva municipal de Sevilla."
)


# Inicializar el estado de la sesión
if "grafo" not in st.session_state:
    st.session_state.grafo = crear_grafo()

if "resultado" not in st.session_state:
    st.session_state.resultado = None

if "configuracion" not in st.session_state:
    st.session_state.configuracion = None

if "error_revision" not in st.session_state:
    st.session_state.error_revision = None


# Función para aprobar o rechazar la respuesta

def reanudar(decision):
    try:
        with st.spinner("Procesando revisión humana..."):
            resultado_final = st.session_state.grafo.invoke(
                Command(resume=decision),
                config=st.session_state.configuracion
            )

        st.session_state.resultado = resultado_final
        print(
            "DEBUG RESULTADO FINAL:",
            resultado_final.get("estado_revision"),
            resultado_final.get("aprobado")
        )
        st.session_state.error_revision = None

    except Exception as error:
        st.session_state.error_revision = str(error)


# Formulario de consulta
with st.form("formulario_consulta"):

    pregunta = st.text_area(
        "Escribe tu pregunta",
        placeholder="¿Qué normas regulan las instalaciones deportivas?"
    )

    imagen = st.file_uploader(
        "Adjuntar imagen (opcional)",
        type=["jpg", "jpeg", "png", "webp"]
    )

    enviar = st.form_submit_button(
        "Consultar",
        type="primary"
    )


# Procesar una nueva consulta
if enviar:

    if not pregunta.strip():
        st.warning("Debes escribir una pregunta.")

    else:
        st.session_state.resultado = None
        st.session_state.error_revision = None

        estado_inicial = {
            "pregunta": pregunta.strip(),
            "agente_actual": "ninguno",
            "respuesta": "",
            "fuentes": [],
            "estado_herramienta": "",
            "iteraciones": 0
        }

        # Guardar imagen si se ha adjuntado
        if imagen is not None:

            carpeta = Path("data/images")
            carpeta.mkdir(parents=True, exist_ok=True)

            ruta = (
                carpeta
                / f"{uuid4().hex}{Path(imagen.name).suffix.lower()}"
            )

            ruta.write_bytes(imagen.getvalue())

            estado_inicial["ruta_imagen"] = str(ruta)

        # Crear identificador único para la consulta
        configuracion = {
            "configurable": {
                "thread_id": str(uuid4())
            },
            "recursion_limit": 10
        }

        st.session_state.configuracion = configuracion

        # Ejecutar el grafo
        with st.spinner("Consultando especialistas..."):

            try:
                st.session_state.resultado = (
                    st.session_state.grafo.invoke(
                        estado_inicial,
                        config=configuracion
                    )
                )

            except Exception as error:
                st.session_state.resultado = None
                st.error(
                    f"Error durante la consulta: {error}"
                )


# Mostrar errores de revisión, si existen
if st.session_state.error_revision:
    st.error(st.session_state.error_revision)


# Mostrar revisión humana o resultado final
resultado = st.session_state.resultado

if resultado is not None:

    # El grafo está esperando una decisión humana
    if "__interrupt__" in resultado:

        interrupcion = resultado["__interrupt__"][0]
        datos = interrupcion.value

        st.subheader("🧑‍⚖️ Revisión humana")

        st.write("**Agente:**", datos["agente"])
        st.write("**Pregunta:**", datos["pregunta"])

        st.markdown("**Respuesta propuesta:**")
        st.write(datos["respuesta_propuesta"])

        # Mostrar fuentes recuperadas
        if datos.get("fuentes"):

            with st.expander("Fuentes documentales"):

                for fuente in datos["fuentes"]:
                    st.write(
                        f"- {fuente['documento']}, "
                        f"página {fuente['pagina']}"
                    )

        # Botones de revisión humana
        st.markdown("### Decisión del revisor")

        columna_aprobar, columna_rechazar = st.columns(2)

        with columna_aprobar:
            st.button(
                "✅ Aprobar",
                key="aprobar_revision",
                on_click=reanudar,
                args=("aprobar",),
                use_container_width=True,
                type="primary"
            )

        with columna_rechazar:
            st.button(
                "❌ Rechazar",
                key="rechazar_revision",
                on_click=reanudar,
                args=("rechazar",),
                use_container_width=True
            )

    # El grafo ha terminado
    else:

        st.subheader("Resultado final")

        if resultado.get("aprobado"):
            st.success("Respuesta aprobada")

        elif resultado.get("estado_revision") == "rechazada":
            st.warning("Respuesta rechazada")

        st.write(resultado.get("respuesta", ""))

        st.caption(
            f"Agente: {resultado.get('agente_actual', 'ninguno')} | "
            f"Estado: {resultado.get('estado_herramienta', '')} | "
            f"Iteraciones: {resultado.get('iteraciones', 0)}"
        )
