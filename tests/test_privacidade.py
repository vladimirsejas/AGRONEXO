from agronexo.privacidade import suprimir_grupos_pequenos

# Dados SIMULADOS, só para teste.
LINHAS = [
    {"grupo": "A", "produtor": "P1", "kg": 10.0},
    {"grupo": "A", "produtor": "P2", "kg": 20.0},
    {"grupo": "B", "produtor": "P3", "kg": 30.0},
    {"grupo": "B", "produtor": "P4", "kg": 40.0},
    {"grupo": "B", "produtor": "P5", "kg": 50.0},
    {"grupo": "B", "produtor": "P5", "kg": 60.0},
]


def test_grupo_pequeno_e_suprimido():
    saida = suprimir_grupos_pequenos(LINHAS, "grupo", "produtor", minimo=3)
    grupo_a = [l for l in saida if l["grupo"] == "A"]
    assert all(l["suprimido"] is True and l["kg"] is None for l in grupo_a)
    assert all(l["produtor"] in ("P1", "P2") for l in grupo_a)


def test_grupo_suficiente_fica_visivel():
    saida = suprimir_grupos_pequenos(LINHAS, "grupo", "produtor", minimo=3)
    grupo_b = [l for l in saida if l["grupo"] == "B"]
    assert all(l["suprimido"] is False for l in grupo_b)
    assert [l["kg"] for l in grupo_b] == [30.0, 40.0, 50.0, 60.0]


def test_entrada_intacta():
    copia = [dict(l) for l in LINHAS]
    suprimir_grupos_pequenos(LINHAS, "grupo", "produtor")
    assert LINHAS == copia
    assert all("suprimido" not in l for l in LINHAS)
