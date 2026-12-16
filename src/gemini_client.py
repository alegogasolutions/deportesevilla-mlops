
import os
import time
from functools import lru_cache

from dotenv import load_dotenv
from google import genai
from google.genai import types, errors


load_dotenv()


# Configuración de modelos
MODELO_PRINCIPAL = "gemini-3.5-flash-lite"
MODELO_ALTERNATIVO = "gemini-3.1-flash-lite"

MODELOS = [
    MODELO_PRINCIPAL,
    MODELO_ALTERNATIVO
]

MAX_INTENTOS = 2
ESPERA_REINTENTO = 2

ERRORES_TEMPORALES = {429, 500, 502, 503, 504}


@lru_cache(maxsize=1)
def obtener_cliente():
    """Crea y reutiliza el cliente de Gemini."""

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
        "Falta GEMINI_API_KEY en el archivo .env"
    )

    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=30000,
            retry_options=types.HttpRetryOptions(
                attempts=1
            )
        )
    )


def generar_texto(prompt):
    """
    Genera texto con Gemini utilizando reintentos
    limitados y un modelo alternativo.
    """

    print("Conectando con Gemini...", flush=True)

    cliente = obtener_cliente()
    ultimo_error = None

    for modelo in MODELOS:

        for intento in range(1, MAX_INTENTOS + 1):

            print(
                f"Modelo: {modelo} | "
                f"Intento: {intento}/{MAX_INTENTOS}",
                flush=True
            )

            try:
                respuesta = cliente.models.generate_content(
                    model=modelo,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.2,
                        max_output_tokens=1024
                    )
                )

                print(
                    f"Respuesta recibida de {modelo}.",
                    flush=True
                )

                return respuesta.text or ""

            except errors.APIError as error:

                ultimo_error = error

                print(
                    f"Error en {modelo}: {error.code}",
                    flush=True
                )

                # No reintentar errores permanentes
                if error.code not in ERRORES_TEMPORALES:
                    raise

                # Esperar antes de reintentar
                if intento < MAX_INTENTOS:

                    print(
                        "Esperando antes de reintentar...",
                        flush=True
                    )

                    time.sleep(ESPERA_REINTENTO)

        print(
            f"Intentos agotados para {modelo}.",
            flush=True
        )

    print(
        "Todos los modelos han fallado.",
        flush=True
    )

    raise ultimo_error
