from threading import RLock
from uuid import uuid4

from langgraph.types import Command

from schemas import AskIn, AskOut, ApproveIn
from src.graph import crear_grafo


class RevisionPendienteError(Exception):
    """El hilo ya tiene una revision pendiente."""


class RevisionNoEncontradaError(Exception):
    """El hilo no tiene ninguna revision pendiente."""


class DecisionConflictivaError(Exception):
    """La revision ya tiene una decision definitiva."""


class AgentService:
    """Adaptador entre la API REST y el grafo multiagente."""

    def __init__(self):
        self.grafo = crear_grafo()
        self.pendientes: dict[str, dict] = {}
        self.lock = RLock()

    @staticmethod
    def crear_estado(pregunta: str) -> dict:
        return {
            "pregunta": pregunta,
            "agente_actual": "ninguno",
            "respuesta": "",
            "fuentes": [],
            "estado_herramienta": "",
            "iteraciones": 0
        }

    @staticmethod
    def crear_configuracion() -> dict:
        return {
            "configurable": {
                "thread_id": str(uuid4())
            },
            "recursion_limit": 10
        }

    @staticmethod
    def formatear_resultado(
        resultado: dict,
        thread_id: str
    ) -> AskOut:

        interrupciones = resultado.get("__interrupt__", [])

        if interrupciones:
            propuesta = interrupciones[0].value

            return AskOut(
                respuesta=propuesta["respuesta_propuesta"],
                thread_id=thread_id,
                done=False,
                pendiente_hitl=True,
                error=None
            )

        estado = resultado.get("estado_herramienta", "")

        return AskOut(
            respuesta=resultado.get("respuesta", ""),
            thread_id=thread_id,
            done=True,
            pendiente_hitl=False,
            error=estado if estado != "ok" else None
        )

    def ask(self, solicitud: AskIn) -> AskOut:

        with self.lock:
            thread_id = solicitud.thread_id

            if thread_id in self.pendientes:
                raise RevisionPendienteError(
                    "El hilo tiene una revision pendiente."
                )

            configuracion = self.crear_configuracion()

            resultado = self.grafo.invoke(
                self.crear_estado(solicitud.pregunta),
                config=configuracion
            )

            if resultado.get("__interrupt__"):

                if solicitud.auto_aprobar:
                    resultado = self.grafo.invoke(
                        Command(resume="aprobar"),
                        config=configuracion
                    )

                if resultado.get("__interrupt__"):
                    self.pendientes[thread_id] = {
                        "configuracion": configuracion,
                        "pregunta": solicitud.pregunta
                    }

            return self.formatear_resultado(
                resultado,
                thread_id
            )

    def approve(self, solicitud: ApproveIn) -> AskOut:

        with self.lock:
            thread_id = solicitud.thread_id

            pendiente = self.pendientes.get(thread_id)

            if pendiente is None:
                raise RevisionNoEncontradaError(
                    "No existe una revision pendiente."
                )

            decision = (
                "aprobar"
                if solicitud.aprobado
                else "rechazar"
            )

            # Recuperar el resultado si ya se resolvio
            # la revision pero fallo su almacenamiento.
            if "resultado_final" in pendiente:

                if pendiente["decision"] != decision:
                    raise DecisionConflictivaError(
                        "La revision ya tiene una decision definitiva."
                    )

                return pendiente["resultado_final"]

            resultado = self.grafo.invoke(
                Command(resume=decision),
                config=pendiente["configuracion"]
            )

            respuesta = self.formatear_resultado(
                resultado,
                thread_id
            )

            if respuesta.done:
                pendiente["resultado_final"] = respuesta
                pendiente["decision"] = decision

            return respuesta

    def confirmar_persistencia(self, thread_id: str):

        with self.lock:
            pendiente = self.pendientes.get(thread_id)

            if pendiente and "resultado_final" in pendiente:
                del self.pendientes[thread_id]

class AgentServicePersistente(AgentService):

    def __init__(self, checkpointer):
        self.grafo = crear_grafo(checkpointer)
        self.lock = RLock()

    @staticmethod
    def configuracion_revision(revision):
        return {
            "configurable": {
                "thread_id": revision.graph_thread_id
            },
            "recursion_limit": 10
        }

    def finalizar(self, revision, respuesta):
        from src.db import finalizar_revision

        finalizar_revision(
            revision.id,
            respuesta.model_dump(mode="json")
        )

        return respuesta

    def ask(self, solicitud):
        from src.db import (
            obtener_revision_activa,
            crear_revision,
            actualizar_revision,
        )

        with self.lock:

            if obtener_revision_activa(solicitud.thread_id):
                raise RevisionPendienteError(
                    "El hilo tiene una revision pendiente."
                )

            revision = crear_revision(
                solicitud.thread_id,
                str(uuid4()),
                solicitud.pregunta,
                solicitud.auto_aprobar,
            )

            configuracion = self.configuracion_revision(
                revision
            )

            resultado = self.grafo.invoke(
                self.crear_estado(solicitud.pregunta),
                config=configuracion,
            )

            if resultado.get("__interrupt__"):

                actualizar_revision(
                    revision.id,
                    estado="pendiente",
                )

                if solicitud.auto_aprobar:
                    return self.approve(
                        ApproveIn(
                            thread_id=solicitud.thread_id,
                            aprobado=True,
                        )
                    )

                return self.formatear_resultado(
                    resultado,
                    solicitud.thread_id,
                )

            respuesta = self.formatear_resultado(
                resultado,
                solicitud.thread_id,
            )

            return self.finalizar(revision, respuesta)

    def approve(self, solicitud):
        from src.db import (
            obtener_revision_activa,
            actualizar_revision,
        )

        with self.lock:

            revision = obtener_revision_activa(
                solicitud.thread_id
            )

            if revision is None:
                raise RevisionNoEncontradaError(
                    "No existe una revision pendiente."
                )

            if (
                revision.decision is not None
                and revision.decision != solicitud.aprobado
            ):
                raise DecisionConflictivaError(
                    "La revision ya tiene una decision definitiva."
                )

            configuracion = self.configuracion_revision(
                revision
            )

            estado = self.grafo.get_state(configuracion)

            if revision.resultado_final is not None:
                respuesta = AskOut.model_validate(
                    revision.resultado_final
                )

                return self.finalizar(revision, respuesta)

            if not estado.values:
                raise RevisionNoEncontradaError(
                    "No existe un checkpoint recuperable."
                )

            if estado.next:

                if "revision_humana" not in estado.next:
                    raise RevisionPendienteError(
                        "La ejecucion no ha llegado a revision humana."
                    )

                actualizar_revision(
                    revision.id,
                    estado="decidida",
                    decision=solicitud.aprobado,
                )

                decision = (
                    "aprobar"
                    if solicitud.aprobado
                    else "rechazar"
                )

                resultado = self.grafo.invoke(
                    Command(resume=decision),
                    config=configuracion,
                )

            else:
                resultado = estado.values

            respuesta = self.formatear_resultado(
                resultado,
                solicitud.thread_id,
            )

            if respuesta.done:

                actualizar_revision(
                    revision.id,
                    estado="resuelta",
                    resultado_final=respuesta.model_dump(
                        mode="json"
                    ),
                )

                return self.finalizar(
                    revision,
                    respuesta
                )

            return respuesta
