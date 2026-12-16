import time

import numpy as np
from google.genai import types, errors

from src.gemini_client import obtener_cliente


MODELO_EMBEDDINGS = "gemini-embedding-001"
DIMENSION_EMBEDDINGS = 384

MAX_INTENTOS = 3
ERRORES_TEMPORALES = {429, 500, 502, 503, 504}


def generar_embeddings(
    textos,
    tipo="RETRIEVAL_DOCUMENT"
):
    """Genera embeddings normalizados mediante Gemini."""

    if not textos:
        return []

    cliente = obtener_cliente()

    for intento in range(1, MAX_INTENTOS + 1):
        try:
            respuesta = cliente.models.embed_content(
                model=MODELO_EMBEDDINGS,
                contents=textos,
                config=types.EmbedContentConfig(
                    task_type=tipo,
                    output_dimensionality=DIMENSION_EMBEDDINGS
                )
            )

            vectores = np.array(
                [e.values for e in respuesta.embeddings],
                dtype=np.float32
            )

            if vectores.shape != (
                len(textos), DIMENSION_EMBEDDINGS
            ):
                raise ValueError(
                    "Dimensiones de embeddings incorrectas"
                )

            normas = np.linalg.norm(
                vectores, axis=1, keepdims=True
            )

            vectores = vectores / np.maximum(
                normas, 1e-12
            )

            return vectores.tolist()

        except errors.APIError as error:
            print(
                f"Error embeddings: {error.code} | "
                f"Intento {intento}/{MAX_INTENTOS}",
                flush=True
            )

            if (
                error.code not in ERRORES_TEMPORALES
                or intento == MAX_INTENTOS
            ):
                raise

            time.sleep(65 if error.code == 429 else 5 * intento)