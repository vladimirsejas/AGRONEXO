import pytest

from agronexo.procedencia import registrar_procedencia

BASE = dict(fonte="INMET", data_coleta="2026-12-04", responsavel="vladimirsejas",
            metodo="download automático", confianca="alta", mundo="observado")


def test_caso_valido():
    assert registrar_procedencia(**BASE) == BASE


@pytest.mark.parametrize("campo", list(BASE))
def test_campo_vazio(campo):
    dados = dict(BASE, **{campo: "  "})
    with pytest.raises(ValueError):
        registrar_procedencia(**dados)


def test_confianca_invalida():
    with pytest.raises(ValueError):
        registrar_procedencia(**dict(BASE, confianca="muito alta"))


def test_mundo_invalido():
    with pytest.raises(ValueError):
        registrar_procedencia(**dict(BASE, mundo="previsto"))
