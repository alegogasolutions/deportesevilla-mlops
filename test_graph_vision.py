
import os
import pytest
from pathlib import Path
from uuid import uuid4
from tempfile import TemporaryDirectory
from unittest.mock import patch

from langgraph.types import Command

from src.graph import crear_grafo


RUTA_IMAGEN = (
    Path(__file__).resolve().parent
    / "data"
    / "images"
    / "pista.jpeg"
)

PREGUNTA = (
    "¿Qué instalaciones deportivas aparecen "
    "en esta imagen?"
)


def crear_estado(ruta_imagen):

    return {
        "pregunta": PREGUNTA,
        "ruta_imagen": str(ruta_imagen),
        "agente_actual": "ninguno",
        "respuesta": "",
        "fuentes": [],
        "estado_herramienta": "",
        "iteraciones": 0
    }


def crear_configuracion():

    return {
        "configurable": {
            "thread_id": str(uuid4())
        },
        "recursion_limit": 10
    }


@pytest.mark.skipif(
    os.getenv("RUN_REAL_TESTS") != "1",
    reason="Requiere Gemini real e imagen deportiva local",
)
def test_integracion_real():

    assert RUTA_IMAGEN.is_file()

    grafo = crear_grafo()

    configuracion = crear_configuracion()

    resultado = grafo.invoke(
        crear_estado(RUTA_IMAGEN),
        config=configuracion
    )

    assert resultado["agente_actual"] == "servicios"
    assert resultado["tipo_consulta"] == "vision"
    assert resultado["estado_herramienta"] == "ok"
    assert resultado["iteraciones"] == 2

    assert resultado["respuesta"].strip()
    assert resultado["fuentes"] == []

    assert "__interrupt__" in resultado

    respuesta_propuesta = resultado["respuesta"]

    resultado_final = grafo.invoke(
        Command(resume="aprobar"),
        config=configuracion
    )

    assert resultado_final["aprobado"] is True

    assert resultado_final["estado_revision"] == (
        "aprobada"
    )

    assert resultado_final["respuesta"] == (
        respuesta_propuesta
    )

    assert resultado_final["iteraciones"] == 2

    assert "__interrupt__" not in resultado_final

    print("[OK] Integración multimodal real aprobada.")

    print("\nRespuesta final:")
    print(resultado_final["respuesta"])


def test_seleccion_agente():

    grafo = crear_grafo()

    configuracion = crear_configuracion()

    respuesta_simulada = (
        "La imagen muestra una pista de atletismo."
    )

    with patch(
        "src.graph.analizar_imagen",
        return_value={
            "estado": "ok",
            "respuesta": respuesta_simulada
        }
    ) as vision, patch(
        "src.graph.consultar_documentos"
    ) as rag, patch(
        "src.graph.consultar_instalaciones"
    ) as instalaciones:

        resultado = grafo.invoke(
            crear_estado(RUTA_IMAGEN),
            config=configuracion
        )

        vision.assert_called_once_with(
            ruta_imagen=str(RUTA_IMAGEN),
            pregunta=PREGUNTA
        )

        rag.assert_not_called()
        instalaciones.assert_not_called()

    assert resultado["agente_actual"] == "servicios"
    assert resultado["tipo_consulta"] == "vision"
    assert resultado["estado_herramienta"] == "ok"
    assert resultado["respuesta"] == respuesta_simulada
    assert resultado["iteraciones"] == 2

    assert "__interrupt__" in resultado

    interrupcion = resultado["__interrupt__"][0].value

    assert interrupcion["tipo"] == "aprobacion"
    assert interrupcion["agente"] == "servicios"

    assert interrupcion["respuesta_propuesta"] == (
        respuesta_simulada
    )

    resultado_final = grafo.invoke(
        Command(resume="aprobar"),
        config=configuracion
    )

    assert resultado_final["aprobado"] is True

    assert resultado_final["estado_revision"] == (
        "aprobada"
    )

    print("[OK] Selección correcta del agente y herramienta.")


def test_rechazo_humano():

    grafo = crear_grafo()

    configuracion = crear_configuracion()

    with patch(
        "src.graph.analizar_imagen",
        return_value={
            "estado": "ok",
            "respuesta": "Descripción multimodal simulada."
        }
    ):

        resultado = grafo.invoke(
            crear_estado(RUTA_IMAGEN),
            config=configuracion
        )

    assert "__interrupt__" in resultado

    resultado_final = grafo.invoke(
        Command(resume="rechazar"),
        config=configuracion
    )

    assert resultado_final["aprobado"] is False

    assert resultado_final["estado_revision"] == (
        "rechazada"
    )

    assert resultado_final["respuesta"] == (
        "La respuesta ha sido rechazada "
        "por el revisor humano."
    )

    assert resultado_final["fuentes"] == []
    assert resultado_final["iteraciones"] == 2

    assert "__interrupt__" not in resultado_final

    print("[OK] Rechazo humano de respuesta multimodal.")


def test_imagen_inexistente():

    grafo = crear_grafo()

    configuracion = crear_configuracion()

    with TemporaryDirectory() as directorio:

        ruta = Path(directorio) / "inexistente.jpeg"

        with patch(
            "src.tools.vision.obtener_cliente"
        ) as cliente:

            resultado = grafo.invoke(
                crear_estado(ruta),
                config=configuracion
            )

            cliente.assert_not_called()

    assert resultado["agente_actual"] == "servicios"
    assert resultado["tipo_consulta"] == "vision"
    assert resultado["estado_herramienta"] == "error"

    assert resultado["respuesta"] == (
        "No se encontró la imagen indicada."
    )

    assert resultado["iteraciones"] == 2
    assert resultado["fuentes"] == []

    assert "__interrupt__" not in resultado

    print("[OK] Imagen inexistente sin revisión humana.")


def test_servicio_no_disponible():

    grafo = crear_grafo()

    configuracion = crear_configuracion()

    mensaje = (
        "El servicio de análisis de imágenes "
        "no está disponible temporalmente."
    )

    with patch(
        "src.graph.analizar_imagen",
        return_value={
            "estado": "servicio_no_disponible",
            "respuesta": mensaje
        }
    ) as vision:

        resultado = grafo.invoke(
            crear_estado(RUTA_IMAGEN),
            config=configuracion
        )

        vision.assert_called_once()

    assert resultado["agente_actual"] == "servicios"
    assert resultado["tipo_consulta"] == "vision"

    assert resultado["estado_herramienta"] == (
        "servicio_no_disponible"
    )

    assert resultado["respuesta"] == mensaje
    assert resultado["iteraciones"] == 2
    assert resultado["fuentes"] == []

    assert "__interrupt__" not in resultado

    print("[OK] Servicio multimodal no disponible controlado.")


def main():

    print("\n=== PRUEBAS DE INTEGRACIÓN MULTIMODAL ===\n")

    test_integracion_real()
    test_seleccion_agente()
    test_rechazo_humano()
    test_imagen_inexistente()
    test_servicio_no_disponible()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 5/5")


if __name__ == "__main__":
    main()
