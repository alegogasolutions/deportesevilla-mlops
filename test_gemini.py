
import os
from unittest.mock import patch, MagicMock

from src.gemini_client import (
    generar_texto,
    obtener_cliente,
    MODELO_PRINCIPAL
)


def test_conexion_real():

    respuesta = generar_texto(
        "Responde únicamente con la palabra HOLA."
    )

    assert isinstance(respuesta, str)
    assert respuesta.strip()

    assert respuesta.strip().upper() == "HOLA", (
        f"Respuesta inesperada: {respuesta}"
    )

    print("[OK] Conexión real con Gemini.")
    print("  Respuesta:", respuesta)


def test_generacion_texto():

    cliente = MagicMock()

    cliente.models.generate_content.return_value.text = (
        "Respuesta de prueba"
    )

    with patch(
        "src.gemini_client.obtener_cliente",
        return_value=cliente
    ):

        respuesta = generar_texto(
            "Pregunta de prueba"
        )

    assert respuesta == "Respuesta de prueba"

    cliente.models.generate_content.assert_called_once()

    argumentos = (
        cliente.models.generate_content.call_args.kwargs
    )

    assert argumentos["contents"] == "Pregunta de prueba"
    assert argumentos["model"] == MODELO_PRINCIPAL

    print("[OK] Generación de texto controlada.")


def test_configuracion_modelo():

    cliente = MagicMock()

    cliente.models.generate_content.return_value.text = (
        "Respuesta simulada"
    )

    with patch(
        "src.gemini_client.obtener_cliente",
        return_value=cliente
    ):

        generar_texto("Consulta de prueba")

    argumentos = (
        cliente.models.generate_content.call_args.kwargs
    )

    configuracion = argumentos["config"]

    assert argumentos["model"] == MODELO_PRINCIPAL
    assert configuracion.temperature == 0.2
    assert configuracion.max_output_tokens == 1024

    print("[OK] Configuración del modelo correcta.")


def test_respuesta_sin_contenido():

    cliente = MagicMock()

    with patch(
        "src.gemini_client.obtener_cliente",
        return_value=cliente
    ):

        for contenido in [None, ""]:

            cliente.models.generate_content.return_value.text = (
                contenido
            )

            respuesta = generar_texto(
                "Consulta de prueba"
            )

            assert respuesta == ""

    print("[OK] Respuesta sin contenido controlada.")


def test_sin_clave_api():

    obtener_cliente.cache_clear()

    try:

        with patch.dict(
            os.environ,
            {"GEMINI_API_KEY": ""}
        ), patch(
            "src.gemini_client.genai.Client"
        ) as constructor:

            try:

                obtener_cliente()

            except ValueError as error:

                assert str(error) == (
                    "Falta GEMINI_API_KEY en el archivo .env"
                )

            else:

                raise AssertionError(
                    "Se esperaba un error por ausencia "
                    "de la clave API."
                )

            constructor.assert_not_called()

    finally:

        obtener_cliente.cache_clear()

    print("[OK] Ausencia de clave API controlada.")


def test_reutilizacion_cliente():

    obtener_cliente.cache_clear()

    try:

        with patch.dict(
            os.environ,
            {"GEMINI_API_KEY": "clave_ficticia_prueba"}
        ), patch(
            "src.gemini_client.genai.Client"
        ) as constructor:

            cliente_1 = obtener_cliente()
            cliente_2 = obtener_cliente()

            assert cliente_1 is cliente_2

            constructor.assert_called_once()

            argumentos = constructor.call_args.kwargs

            assert argumentos["api_key"] == (
                "clave_ficticia_prueba"
            )

            opciones = argumentos["http_options"]

            assert opciones.timeout == 30000
            assert opciones.retry_options.attempts == 1

    finally:

        obtener_cliente.cache_clear()

    print("[OK] Reutilización y configuración del cliente.")


def main():

    print("\n=== PRUEBAS DE GEMINI ===\n")

    test_conexion_real()
    test_generacion_texto()
    test_configuracion_modelo()
    test_respuesta_sin_contenido()
    test_sin_clave_api()
    test_reutilizacion_cliente()

    print("\n=== RESULTADOS ===")
    print("Pruebas superadas: 6/6")


if __name__ == "__main__":
    main()
