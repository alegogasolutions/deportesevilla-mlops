import pytest

from src.graph import supervisor


@pytest.mark.parametrize("pregunta", [
    "Cuanto cuesta reservar una pista de padel durante 2 horas con iluminacion?",
    "¿Cuánto cuesta reservar una pista de pádel durante 2 horas con iluminación?",
    "Cuanto vale una pista de padel durante 2 horas con iluminacion?",
    "Cuanto me costaria reservar padel durante 2 horas con iluminacion?",
    "Calcula un presupuesto de padel de 2 horas con iluminacion",
])
def test_intencion_presupuesto(pregunta):
    resultado = supervisor({
        "pregunta": pregunta,
        "iteraciones": 0
    })

    assert resultado["agente_actual"] == "documental"
    assert resultado["tipo_consulta"] == "presupuesto"
    assert resultado["duracion_minutos"] == 120
    assert resultado["modalidad"] == "entrenamiento"
    assert resultado["iluminacion"] is True


@pytest.mark.parametrize("pregunta, agente, tipo", [
    (
        "Que establece el reglamento sobre las reservas de pistas deportivas?",
        "documental",
        "documental"
    ),
    (
        "Que instalaciones de padel hay en Sevilla?",
        "servicios",
        "instalaciones"
    ),
])
def test_otras_intenciones(pregunta, agente, tipo):
    resultado = supervisor({
        "pregunta": pregunta,
        "iteraciones": 0
    })

    assert resultado["agente_actual"] == agente
    assert resultado["tipo_consulta"] == tipo