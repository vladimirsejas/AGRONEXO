import sqlite3

import pytest

from agronexo.banco import EVENTOS, criar_banco

TABELAS = {
    "fontes", "produtores", "propriedades", "culturas", "safras", "escolas",
    "compras_publicas", "precos", "clima", "lotes", "eventos", "entregas",
    "recebimentos", "perdas", "previsoes",
}


def test_todas_as_tabelas_existem():
    con = criar_banco(":memory:")
    achadas = {l[0] for l in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert TABELAS <= achadas


def test_evento_valido_e_invalido():
    con = criar_banco(":memory:")
    for tipo in EVENTOS:
        con.execute("INSERT INTO eventos (tipo, data_hora, mundo) VALUES (?, ?, ?)",
                    (tipo, "2026-12-04T10:00:00", "observado"))
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO eventos (tipo, data_hora, mundo) VALUES (?, ?, ?)",
                    ("EVENTO_INVENTADO", "2026-12-04T10:00:00", "observado"))


def test_mundo_invalido_e_rejeitado():
    con = criar_banco(":memory:")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO eventos (tipo, data_hora, mundo) VALUES (?, ?, ?)",
                    ("LOTE_CRIADO", "2026-12-04T10:00:00", "previsto"))


def test_produtores_nao_tem_coluna_de_nome():
    con = criar_banco(":memory:")
    colunas = {l[1] for l in con.execute("PRAGMA table_info(produtores)")}
    assert "nome" not in colunas and "codigo" in colunas
