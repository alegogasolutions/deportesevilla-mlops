
import re
import unicodedata

from rank_bm25 import BM25Okapi

from src.embed import generar_embeddings
from src.index import obtener_coleccion



def tokenizar(texto):
    """
    Normaliza el texto, elimina palabras poco
    relevantes y divide el contenido en tokens.
    """

    palabras_ignoradas = {
        "a", "al", "ante", "bajo", "con",
        "contra", "de", "del", "desde",
        "durante", "en", "entre", "hacia",
        "hasta", "para", "por", "segun",
        "sin", "sobre", "tras",
        "el", "la", "los", "las",
        "un", "una", "unos", "unas",
        "y", "o", "que", "cual", "cuales",
        "como", "cuando", "donde",
        "es", "son", "se", "su", "sus",
        "me", "mi", "lo", "le",
        "indica", "indicar", "dime",
        "explica", "documento", "pagina",
        "paginas", "oficial"
    }

    texto = "".join(
        caracter
        for caracter in unicodedata.normalize(
            "NFD", texto.lower()
        )
        if unicodedata.category(caracter) != "Mn"
    )

    tokens = re.findall(r"\b\w+\b", texto)

    return [
        token
        for token in tokens
        if token not in palabras_ignoradas
    ]


def obtener_terminos_prioritarios(pregunta):
    """
    Identifica términos deportivos específicos
    presentes en la consulta.
    """

    deportes = {
        "padel",
        "tenis",
        "futbol",
        "baloncesto",
        "natacion",
        "piscina",
        "piscinas",
        "atletismo",
        "voleibol",
        "balonmano",
        "squash",
        "fronton",
        "rocodromo",
        "gimnasio",
        "musculacion",
        "esgrima",
        "senderismo",
        "petanca",
        "rugby",
        "hockey",
        "beisbol"
    }

    tokens = set(tokenizar(pregunta))

    return tokens.intersection(deportes)




def buscar_documentos(pregunta, top_k=8):
    """
    Recuperación híbrida:
    - Búsqueda semántica con ChromaDB.
    - Búsqueda léxica con BM25.
    - Combinación mediante Reciprocal Rank Fusion.
    """

    if not pregunta.strip() or top_k <= 0:
        return []

    coleccion = obtener_coleccion()

    total = coleccion.count()

    if total == 0:
        return []

    candidatos = min(top_k * 3, total)

    # 1. Búsqueda semántica

    vector_pregunta = generar_embeddings(
        [pregunta],
        tipo="RETRIEVAL_QUERY"
    )[0]

    semanticos = coleccion.query(
        query_embeddings=[vector_pregunta],
        n_results=candidatos,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    # 2. Recuperar los fragmentos indexados

    almacenados = coleccion.get(
        include=["documents", "metadatas"]
    )

    ids = almacenados["ids"]
    textos = almacenados["documents"]
    metadatos = almacenados["metadatas"]

    # 3. Búsqueda léxica con BM25

    corpus = [
        tokenizar(texto)
        for texto in textos
    ]

    bm25 = BM25Okapi(corpus)

    puntuaciones = bm25.get_scores(
        tokenizar(pregunta)
    )

    indices_lexicos = sorted(
        range(len(textos)),
        key=lambda i: puntuaciones[i],
        reverse=True
    )

    indices_lexicos = [
        i for i in indices_lexicos
        if puntuaciones[i] > 0
    ][:candidatos]

    # 4. Combinar ambos rankings con RRF

    documentos = {}
    constante_rrf = 60

    for posicion, (
        identificador,
        texto,
        metadata,
        distancia
    ) in enumerate(zip(
        semanticos["ids"][0],
        semanticos["documents"][0],
        semanticos["metadatas"][0],
        semanticos["distances"][0]
    ), start=1):

        documentos[identificador] = {
            "texto": texto,
            "fuente": metadata["fuente"],
            "pagina": metadata["pagina"],
            "distancia": distancia,
            "puntuacion_hibrida": (
                1 / (constante_rrf + posicion)
            ),
            "metodo": "semantico"
        }

    for posicion, indice in enumerate(
        indices_lexicos,
        start=1
    ):

        identificador = ids[indice]

        puntuacion = (
            1 / (constante_rrf + posicion)
        )

        if identificador in documentos:

            documentos[identificador][
                "puntuacion_hibrida"
            ] += puntuacion

            documentos[identificador][
                "metodo"
            ] = "hibrido"

        else:

            documentos[identificador] = {
                "texto": textos[indice],
                "fuente": metadatos[indice]["fuente"],
                "pagina": metadatos[indice]["pagina"],
                "distancia": None,
                "puntuacion_hibrida": puntuacion,
                "metodo": "lexico"
            }

    
    # 5. Priorizar términos deportivos específicos

    terminos_prioritarios = (
        obtener_terminos_prioritarios(pregunta)
    )

    if terminos_prioritarios:

        for indice, texto in enumerate(textos):

            tokens_documento = set(tokenizar(texto))

            coincidencias = (
                terminos_prioritarios
                .intersection(tokens_documento)
            )

            if not coincidencias:
                continue

            identificador = ids[indice]

            if identificador not in documentos:

                documentos[identificador] = {
                    "texto": texto,
                    "fuente": metadatos[indice]["fuente"],
                    "pagina": metadatos[indice]["pagina"],
                    "distancia": None,
                    "puntuacion_hibrida": 0.0,
                    "metodo": "coincidencia_directa"
                }

            documentos[identificador][
                "puntuacion_hibrida"
            ] += 0.05 * len(coincidencias)

    # 6. Ordenar los resultados

    resultados = sorted(
        documentos.values(),
        key=lambda documento: documento[
            "puntuacion_hibrida"
        ],
        reverse=True
    )

    return resultados[:top_k]

