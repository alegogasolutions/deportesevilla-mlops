from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints, StrictBool


TextoNoVacio = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1
    )
]


class AskIn(BaseModel):
    """Solicitud de consulta al sistema multiagente."""

    pregunta: TextoNoVacio
    thread_id: TextoNoVacio
    auto_aprobar: StrictBool = True


class AskOut(BaseModel):
    """Respuesta del sistema multiagente."""

    respuesta: str
    thread_id: str
    done: bool
    pendiente_hitl: bool
    error: str | None = None


class ApproveIn(BaseModel):
    """Decision humana sobre una respuesta pendiente."""

    thread_id: TextoNoVacio
    aprobado: StrictBool


class MessageOut(BaseModel):
    """Mensaje almacenado en el historial."""

    role: Literal["user", "assistant"]
    content: str
    created_at: datetime