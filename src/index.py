
from pathlib import Path
import hashlib
import time

import chromadb

from src.embed import generar_embeddings


RUTA_DB = "data/chroma"
NOMBRE_COLECCION = "deportesevilla"


def obtener_coleccion():
    """Conecta con ChromaDB y reutiliza su colección."""
    Path(RUTA_DB).mkdir(parents=True, exist_ok=True)

    cliente = chromadb.PersistentClient(path=RUTA_DB)

    return cliente.get_or_create_collection(
        name=NOMBRE_COLECCION,
        metadata={"hnsw:space": "cosine"}
    )


def indexar_documentos(chunks):
    """Guarda los fragmentos y sus vectores en ChromaDB."""
    if not chunks:
        print("No hay fragmentos para indexar.")
        return 0

    coleccion = obtener_coleccion()

    # Identificadores estables para evitar duplicados
    ids = [
        hashlib.sha256(
            (
                f"{chunk['fuente']}|"
                f"{chunk['pagina']}|"
                f"{chunk['fragmento']}"
            ).encode("utf-8")
        ).hexdigest()
        for chunk in chunks
    ]

    textos = [chunk["texto"] for chunk in chunks]

    metadatos = [
        {
            "fuente": chunk["fuente"],
            "pagina": chunk["pagina"],
            "fragmento": chunk["fragmento"]
        }
        for chunk in chunks
    ]

    # Procesamos por lotes para controlar la memoria
    tamano_lote = 32

    for inicio in range(0, len(chunks), tamano_lote):
        fin = inicio + tamano_lote

        textos_lote = textos[inicio:fin]
        vectores = generar_embeddings(textos_lote)
        print(
            f"Fragmentos procesados: {min(fin, len(chunks))}/{len(chunks)}",
            flush=True
        )

        time.sleep(25)

        coleccion.upsert(
            ids=ids[inicio:fin],
            documents=textos_lote,
            embeddings=vectores,
            metadatas=metadatos[inicio:fin]
        )

    return coleccion.count()
