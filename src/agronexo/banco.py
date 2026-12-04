"""Banco SQLite do AGRONEXO: simples, portátil e fácil de auditar."""

import sqlite3

EVENTOS = (
    "PLANTIO_REGISTRADO", "COLHEITA_REALIZADA", "LOTE_CRIADO", "LOTE_EXPEDIDO",
    "LOTE_RECEBIDO", "LOTE_REJEITADO", "CARDAPIO_PLANEJADO", "COMPRA_REALIZADA",
    "PREVISAO_ATUALIZADA",
)
_LISTA_EVENTOS = ", ".join("'%s'" % e for e in EVENTOS)

ESQUEMA = """
CREATE TABLE fontes (
    id INTEGER PRIMARY KEY,
    fonte TEXT NOT NULL,
    data_coleta TEXT NOT NULL,
    responsavel TEXT NOT NULL,
    metodo TEXT NOT NULL,
    confianca TEXT NOT NULL CHECK (confianca IN ('alta','media','baixa')),
    mundo TEXT NOT NULL CHECK (mundo IN ('observado','informado','inferido'))
);
CREATE TABLE produtores (
    id INTEGER PRIMARY KEY,
    codigo TEXT NOT NULL UNIQUE,
    associacao TEXT,
    localizacao_aproximada TEXT
);
CREATE TABLE propriedades (
    id INTEGER PRIMARY KEY,
    produtor_id INTEGER NOT NULL REFERENCES produtores(id),
    localizacao_aproximada TEXT,
    area_ha REAL
);
CREATE TABLE culturas (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE
);
CREATE TABLE safras (
    id INTEGER PRIMARY KEY,
    propriedade_id INTEGER NOT NULL REFERENCES propriedades(id),
    cultura_id INTEGER NOT NULL REFERENCES culturas(id),
    area_plantada_ha REAL,
    data_plantio TEXT,
    fonte_id INTEGER REFERENCES fontes(id)
);
CREATE TABLE escolas (
    id INTEGER PRIMARY KEY,
    codigo TEXT NOT NULL UNIQUE,
    regiao TEXT
);
CREATE TABLE compras_publicas (
    id INTEGER PRIMARY KEY,
    escola_id INTEGER REFERENCES escolas(id),
    cultura_id INTEGER REFERENCES culturas(id),
    quantidade_kg REAL,
    preco_unitario REAL,
    periodo TEXT,
    fonte_id INTEGER REFERENCES fontes(id)
);
CREATE TABLE precos (
    id INTEGER PRIMARY KEY,
    cultura_id INTEGER REFERENCES culturas(id),
    data TEXT NOT NULL,
    preco REAL NOT NULL,
    unidade TEXT,
    fonte_id INTEGER REFERENCES fontes(id)
);
CREATE TABLE clima (
    id INTEGER PRIMARY KEY,
    estacao TEXT NOT NULL,
    data_hora TEXT NOT NULL,
    temperatura_c REAL,
    umidade_pct REAL,
    chuva_mm REAL,
    fonte_id INTEGER REFERENCES fontes(id)
);
CREATE TABLE lotes (
    id INTEGER PRIMARY KEY,
    codigo TEXT NOT NULL UNIQUE,
    safra_id INTEGER REFERENCES safras(id),
    cultura_id INTEGER REFERENCES culturas(id)
);
CREATE TABLE eventos (
    id INTEGER PRIMARY KEY,
    lote_id INTEGER REFERENCES lotes(id),
    tipo TEXT NOT NULL CHECK (tipo IN (%s)),
    data_hora TEXT NOT NULL,
    mundo TEXT NOT NULL CHECK (mundo IN ('observado','informado','inferido')),
    fonte_id INTEGER REFERENCES fontes(id)
);
CREATE TABLE entregas (
    id INTEGER PRIMARY KEY,
    lote_id INTEGER NOT NULL REFERENCES lotes(id),
    escola_id INTEGER REFERENCES escolas(id),
    peso_informado_kg REAL,
    data_hora TEXT,
    fonte_id INTEGER REFERENCES fontes(id)
);
CREATE TABLE recebimentos (
    id INTEGER PRIMARY KEY,
    entrega_id INTEGER NOT NULL REFERENCES entregas(id),
    peso_observado_kg REAL,
    temperatura_c REAL,
    umidade_pct REAL,
    data_hora TEXT,
    fonte_id INTEGER REFERENCES fontes(id)
);
CREATE TABLE perdas (
    id INTEGER PRIMARY KEY,
    recebimento_id INTEGER NOT NULL REFERENCES recebimentos(id),
    quantidade_kg REAL NOT NULL,
    motivo TEXT,
    fonte_id INTEGER REFERENCES fontes(id)
);
CREATE TABLE previsoes (
    id INTEGER PRIMARY KEY,
    modelo TEXT NOT NULL,
    versao TEXT NOT NULL,
    data TEXT NOT NULL,
    valor REAL NOT NULL,
    fonte_id INTEGER REFERENCES fontes(id)
);
""" % _LISTA_EVENTOS


def criar_banco(caminho):
    """Cria o banco no `caminho` (ou em memória com ':memory:') e devolve a conexão."""
    conexao = sqlite3.connect(caminho)
    conexao.execute("PRAGMA foreign_keys = ON")
    conexao.executescript(ESQUEMA)
    conexao.commit()
    return conexao
