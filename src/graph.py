from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from langgraph.checkpoint.memory import MemorySaver

from src.state import EstadoAgentes
from src.seguridad import ejecutar_herramienta, HerramientaNoAutorizada

from src.tools.rag_ask import consultar_documentos
from src.tools.vision import analizar_imagen
from src.tools.instalaciones import consultar_instalaciones
from src.tools.tarifas import consultar_tarifa_padel
from src.tools.presupuesto import calcular_presupuesto_padel
from src.tools.parametros_presupuesto import (
    extraer_parametros_presupuesto,
    normalizar_texto
)


MAX_ITERACIONES = 4


def limite_alcanzado() -> dict:
    """Devuelve un error controlado de iteraciones."""

    return {
        "respuesta": (
            "No se puede continuar: "
            "se ha alcanzado el límite de iteraciones."
        ),
        "fuentes": [],
        "estado_herramienta": "limite_alcanzado"
    }


def bloqueo_herramienta(estado: EstadoAgentes, agente: str, error: HerramientaNoAutorizada) -> dict:
    """Finaliza de forma controlada una ejecución no autorizada."""
    return {
        "agente_actual": "ninguno" if agente == "supervisor" else agente,
        "respuesta": str(error),
        "fuentes": [],
        "presupuesto": {},
        "estado_herramienta": "herramienta_no_autorizada",
        "iteraciones": estado["iteraciones"] + 1
    }


def supervisor(estado: EstadoAgentes) -> dict:
    """Decide qué especialista debe atender la pregunta."""

    if estado["iteraciones"] >= MAX_ITERACIONES:
        print("Supervisor → Límite de iteraciones alcanzado")

        return {
            **limite_alcanzado(),
            "agente_actual": "ninguno"
        }

    pregunta = normalizar_texto(estado["pregunta"])

    palabras_documentales = [
        "reglamento",
        "normas",
        "precio",
        "tarifa",
        "ordenanza",
        "derechos",
        "obligaciones"
    ]

    palabras_presupuesto = [
        "presupuesto",
        "calcular",
        "calcula",
        "cuanto cuesta",
        "cuanto costaria",
        "cuanto vale",
        "cuanto tendria que pagar",
        "cuanto tengo que pagar",
        "cuanto me costaria",
        "cuanto debo pagar"
    ]

    # Prioridad 1: análisis de imágenes.
    if estado.get("ruta_imagen"):

        agente = "servicios"
        tipo_consulta = "vision"

    # Prioridad 2: presupuestos.
    elif any(
        palabra in pregunta
        for palabra in palabras_presupuesto
    ):

        print("Supervisor → Consulta de presupuesto")

        try:
            parametros = ejecutar_herramienta(
                "supervisor", "extraer_parametros_presupuesto", extraer_parametros_presupuesto,
                estado["pregunta"]
            )
        except HerramientaNoAutorizada as error:
            return bloqueo_herramienta(estado, "supervisor", error)

        if parametros["estado"] != "ok":

            return {
                "agente_actual": "ninguno",
                "tipo_consulta": "presupuesto",
                "respuesta": parametros["mensaje"],
                "fuentes": [],
                "estado_herramienta": parametros["estado"],
                "iteraciones": estado["iteraciones"] + 1
            }

        print("Supervisor → Parámetros identificados")
        print("Supervisor → Agente seleccionado: documental")

        return {
            "agente_actual": "documental",
            "tipo_consulta": "presupuesto",
            "duracion_minutos": parametros["duracion_minutos"],
            "modalidad": parametros["modalidad"],
            "iluminacion": parametros["iluminacion"],
            "iteraciones": estado["iteraciones"] + 1
        }

    # Prioridad 3: consultas documentales.
    elif any(
        palabra in pregunta
        for palabra in palabras_documentales
    ):

        agente = "documental"
        tipo_consulta = "documental"

    # Prioridad 4: instalaciones deportivas.
    else:

        agente = "servicios"
        tipo_consulta = "instalaciones"

    print(f"Supervisor → Agente seleccionado: {agente}")

    return {
        "agente_actual": agente,
        "tipo_consulta": tipo_consulta,
        "iteraciones": estado["iteraciones"] + 1
    }


def agente_documental(estado: EstadoAgentes) -> dict:
    """Resuelve consultas documentales y recupera tarifas."""

    print("Ejecutando agente documental...")

    if estado["iteraciones"] >= MAX_ITERACIONES:
        return limite_alcanzado()

    # Recuperación de tarifas para el agente de servicios.
    if estado.get("tipo_consulta") == "presupuesto":

        print("Herramienta seleccionada: tarifas RAG")

        try:
            tarifa = ejecutar_herramienta(
                "documental", "consultar_tarifa_padel", consultar_tarifa_padel
            )
        except HerramientaNoAutorizada as error:
            return bloqueo_herramienta(estado, "documental", error)

        if tarifa["estado"] != "ok":

            return {
                "respuesta": tarifa.get(
                    "mensaje",
                    "No se pudo recuperar la tarifa."
                ),
                "fuentes": tarifa.get("fuentes", []),
                "estado_herramienta": tarifa["estado"],
                "iteraciones": estado["iteraciones"] + 1
            }

        print("Documental → Tarifa AS6 recuperada")
        print("Documental → Compartiendo tarifa con servicios")

        return {
            "agente_actual": "documental",
            "tarifa": tarifa,
            "respuesta": "Tarifa recuperada correctamente.",
            "fuentes": tarifa["fuentes"],
            "estado_herramienta": "ok",
            "iteraciones": estado["iteraciones"] + 1
        }

    # Consulta documental convencional.
    try:
        resultado = ejecutar_herramienta(
            "documental", "consultar_documentos", consultar_documentos,
            estado["pregunta"]
        )
    except HerramientaNoAutorizada as error:
        return bloqueo_herramienta(estado, "documental", error)

    return {
        "agente_actual": "documental",
        "respuesta": resultado["respuesta"],
        "fuentes": resultado["fuentes"],
        "estado_herramienta": resultado["estado"],
        "iteraciones": estado["iteraciones"] + 1
    }


def extraer_busqueda_deportiva(pregunta: str) -> str:
    """Identifica el deporte mediante palabras clave."""

    pregunta = pregunta.lower()

    deportes = {
        "piscina": [
            "piscina", "natación", "natacion", "nadar"
        ],
        "pádel": [
            "pádel", "padel"
        ],
        "fútbol": [
            "fútbol", "futbol"
        ],
        "baloncesto": [
            "baloncesto", "basket"
        ],
        "tenis": [
            "tenis"
        ],
        "atletismo": [
            "atletismo"
        ],
        "voleibol": [
            "voleibol", "volleyball"
        ],
        "balonmano": [
            "balonmano"
        ],
        "gimnasio": [
            "gimnasio", "musculación", "musculacion"
        ],
        "esgrima": [
            "esgrima"
        ]
    }

    for deporte, variantes in deportes.items():

        if any(
            variante in pregunta
            for variante in variantes
        ):
            return deporte

    return ""


def formatear_instalaciones(resultado: dict) -> str:
    """Convierte los datos de la API en una respuesta legible."""

    if resultado["estado"] != "ok":

        return resultado.get(
            "mensaje",
            "No se pudo consultar el censo deportivo."
        )

    instalaciones = resultado["instalaciones"]
    busqueda = resultado.get("busqueda_original", "")

    if not instalaciones:

        return (
            "No se han encontrado coincidencias en el "
            "censo deportivo de Sevilla para la búsqueda "
            f"'{busqueda or 'general'}'.\n\n"
            "Esto no significa necesariamente que no "
            "existan instalaciones de este tipo.\n\n"
            f"**Fuente:** {resultado['fuente']}"
        )

    lineas = [
        "### Instalaciones deportivas de Sevilla",
        "",
        f"**Búsqueda:** {busqueda or 'General'}",
        "",
        (
            "**Registros coincidentes en el censo:** "
            f"{resultado['total_registros']}"
        ),
        "",
        (
            "**Instalaciones mostradas:** "
            f"{resultado['instalaciones_recuperadas']}"
        ),
        ""
    ]

    for numero, instalacion in enumerate(
        instalaciones,
        start=1
    ):

        espacios = ", ".join(
            instalacion["espacios_deportivos"]
        ) or "No disponible"

        codigo_postal = (
            instalacion["codigo_postal"]
            or "No disponible"
        )

        lineas.extend([
            f"**{numero}. {instalacion['nombre']}**",
            "",
            f"- Dirección: {instalacion['direccion']}",
            f"- Código postal: {codigo_postal}",
            f"- Municipio: {instalacion['municipio']}",
            f"- Espacios deportivos recuperados: {espacios}",
            ""
        ])

    lineas.extend([
        "---",
        "",
        f"**Fuente oficial:** {resultado['fuente']}",
        "",
        f"[Consultar datos originales]({resultado['url_consulta']})",
        "",
        "**Aviso:** Los resultados son una muestra del censo. "
        "Pueden incluir instalaciones públicas y privadas. "
        "No se garantiza su acceso público, disponibilidad, "
        "horarios ni titularidad municipal."
    ])

    return "\n".join(lineas)


def formatear_presupuesto(resultado: dict) -> str:
    """Convierte el presupuesto en una respuesta legible."""

    if resultado["estado"] != "ok":

        return resultado.get(
            "mensaje",
            "No se pudo calcular el presupuesto."
        )

    iluminacion = (
        "Sí" if resultado["iluminacion"] else "No"
    )

    modalidad = (
        "Competición"
        if resultado["modalidad"] == "competicion"
        else "Entrenamiento"
    )

    lineas = [
        "### Presupuesto de alquiler de pista de pádel",
        "",
        f"**Código de tarifa:** {resultado['codigo_tarifa']}",
        "",
        f"- Modalidad: {modalidad}",
        f"- Duración: {resultado['duracion_minutos']} minutos",
        f"- Iluminación: {iluminacion}",
        f"- Bloques de facturación: {resultado['bloques']}",
        f"- Duración por bloque: {resultado['unidad_minutos']} minutos",
        f"- Precio base por bloque: {resultado['precio_base']} €",
        f"- Suplemento por bloque: {resultado['suplemento_luz']} €",
        f"- Precio total por bloque: {resultado['precio_unitario']} €",
        "",
        (
            "**Operación:** "
            f"{resultado['bloques']} × "
            f"{resultado['precio_unitario']} €"
        ),
        "",
        f"**Presupuesto total: {resultado['total']} €**",
        "",
        "### Fuentes documentales",
        ""
    ]

    for fuente in resultado["fuentes"]:

        lineas.append(
            f"- {fuente['documento']}, "
            f"página {fuente['pagina']}"
        )

    lineas.extend([
        "",
        f"**Aviso:** {resultado['aviso']}"
    ])

    return "\n".join(lineas)


def agente_servicios(estado: EstadoAgentes) -> dict:
    """Ejecuta las herramientas del agente de servicios."""

    print("Ejecutando agente de servicios...")

    if estado["iteraciones"] >= MAX_ITERACIONES:
        return limite_alcanzado()

    pregunta = estado["pregunta"].lower()
    ruta_imagen = estado.get("ruta_imagen", "")

    # Herramienta 1: visión.
    if ruta_imagen:

        print("Herramienta seleccionada: visión")

        try:
            resultado = ejecutar_herramienta(
                "servicios", "analizar_imagen", analizar_imagen,
                ruta_imagen=ruta_imagen,
                pregunta=estado["pregunta"]
            )
        except HerramientaNoAutorizada as error:
            return bloqueo_herramienta(estado, "servicios", error)

    # Herramienta 2: presupuesto documental.
    elif estado.get("tipo_consulta") == "presupuesto":

        print("Servicios → Recibiendo tarifa del agente documental")
        print("Herramienta seleccionada: calculadora")

        tarifa = estado.get("tarifa")

        if not tarifa:

            return {
                "agente_actual": "servicios",
                "respuesta": "No se ha recibido una tarifa válida.",
                "fuentes": [],
                "estado_herramienta": "error",
                "iteraciones": estado["iteraciones"] + 1
            }

        try:
            presupuesto = ejecutar_herramienta(
                "servicios", "calcular_presupuesto_padel", calcular_presupuesto_padel,
                tarifa=tarifa,
                minutos=estado["duracion_minutos"],
                modalidad=estado["modalidad"],
                iluminacion=estado["iluminacion"]
            )
        except HerramientaNoAutorizada as error:
            return bloqueo_herramienta(estado, "servicios", error)

        return {
            "agente_actual": "servicios",
            "presupuesto": presupuesto,
            "respuesta": formatear_presupuesto(presupuesto),
            "fuentes": presupuesto.get(
                "fuentes",
                tarifa.get("fuentes", [])
            ),
            "estado_herramienta": presupuesto["estado"],
            "iteraciones": estado["iteraciones"] + 1
        }

    # Herramienta 3: API de instalaciones deportivas.
    else:

        print("Herramienta seleccionada: instalaciones HTTP")

        busqueda = extraer_busqueda_deportiva(
            estado["pregunta"]
        )

        indicadores_instalaciones = [
            "instalación",
            "instalaciones",
            "centro deportivo",
            "centros deportivos",
            "equipamientos deportivos"
        ]

        if not busqueda and not any(
            indicador in pregunta
            for indicador in indicadores_instalaciones
        ):

            resultado = {
                "estado": "consulta_no_reconocida",
                "respuesta": (
                    "No he podido identificar el deporte "
                    "o servicio solicitado. Puedes preguntar "
                    "por instalaciones deportivas, piscinas, "
                    "pádel, fútbol o baloncesto."
                )
            }

        else:

            try:
                resultado_instalaciones = ejecutar_herramienta(
                    "servicios", "consultar_instalaciones", consultar_instalaciones,
                    busqueda=busqueda,
                    limite=20
                )
            except HerramientaNoAutorizada as error:
                return bloqueo_herramienta(estado, "servicios", error)

            resultado = {
                "estado": resultado_instalaciones["estado"],
                "respuesta": formatear_instalaciones(
                    resultado_instalaciones
                )
            }

    return {
        "agente_actual": "servicios",
        "respuesta": resultado["respuesta"],
        "fuentes": [],
        "estado_herramienta": resultado["estado"],
        "iteraciones": estado["iteraciones"] + 1
    }


def revision_humana(estado: EstadoAgentes) -> dict:
    """Solicita aprobación humana antes de publicar la respuesta."""

    print("Revisión humana → Esperando aprobación...")

    decision = interrupt({
        "tipo": "aprobacion",
        "pregunta": estado["pregunta"],
        "agente": estado["agente_actual"],
        "respuesta_propuesta": estado["respuesta"],
        "fuentes": estado["fuentes"],
        "mensaje": "¿Apruebas esta respuesta?"
    })

    if decision == "aprobar":

        print("Revisión humana → Respuesta aprobada")

        return {
            "aprobado": True,
            "estado_revision": "aprobada"
        }

    print("Revisión humana → Respuesta rechazada")

    return {
        "aprobado": False,
        "estado_revision": "rechazada",
        "respuesta": (
            "La respuesta ha sido rechazada "
            "por el revisor humano."
        ),
        "fuentes": [],
        "presupuesto": {}
    }


def elegir_agente(estado: EstadoAgentes) -> str:
    """Indica a LangGraph qué especialista debe ejecutar."""

    return estado["agente_actual"]


def validar_respuesta(estado: EstadoAgentes) -> str:
    """Decide si la respuesta debe pasar por revisión humana."""

    if estado.get("estado_herramienta") == "ok":

        print("Validación → Respuesta disponible")

        return "revision_humana"

    print(
        "Validación → Revisión humana omitida. "
        f"Estado: {estado.get('estado_herramienta')}"
    )

    return "finalizar"


def decidir_despues_documental(
    estado: EstadoAgentes
) -> str:
    """Permite la colaboración entre los especialistas."""

    if estado.get("estado_herramienta") != "ok":

        return validar_respuesta(estado)

    if estado.get("tipo_consulta") == "presupuesto":

        print("LangGraph → Documental a servicios")

        return "servicios"

    return validar_respuesta(estado)


def crear_grafo(checkpointer=None):

    grafo = StateGraph(EstadoAgentes)

    # Nodos.
    grafo.add_node("supervisor", supervisor)
    grafo.add_node("documental", agente_documental)
    grafo.add_node("servicios", agente_servicios)
    grafo.add_node("revision_humana", revision_humana)

    # Inicio.
    grafo.add_edge(START, "supervisor")

    # Selección del especialista.
    grafo.add_conditional_edges(
        "supervisor",
        elegir_agente,
        {
            "documental": "documental",
            "servicios": "servicios",
            "ninguno": END
        }
    )

    # Colaboración entre agentes.
    grafo.add_conditional_edges(
        "documental",
        decidir_despues_documental,
        {
            "servicios": "servicios",
            "revision_humana": "revision_humana",
            "finalizar": END
        }
    )

    # Validación del agente de servicios.
    grafo.add_conditional_edges(
        "servicios",
        validar_respuesta,
        {
            "revision_humana": "revision_humana",
            "finalizar": END
        }
    )

    # Finalización después de la revisión.
    grafo.add_edge("revision_humana", END)

    # Persistencia durante la interrupción.
    memoria = checkpointer if checkpointer is not None else MemorySaver()

    return grafo.compile(checkpointer=memoria)