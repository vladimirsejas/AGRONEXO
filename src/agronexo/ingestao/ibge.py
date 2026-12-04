"""Dados do IBGE: API de localidades e API do SIDRA (respostas pequenas em JSON)."""

import json
from pathlib import Path

from .comum import baixar_bytes, gravar_procedencia_arquivo

COD_RIO_CLARO = 3543907
URL_LOCALIDADE = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios/%d"
URL_SIDRA = "https://apisidra.ibge.gov.br/values/%s"

# Consultas prontas. Tabela 5457 (PAM, lavouras): variáveis conferidas nos metadados do
# IBGE em 04/12/2026 (8331 área plantada, 216 área colhida, 214 quantidade produzida,
# 112 rendimento médio, 215 valor da produção). A população (tabela 6579) funcionou em
# download real. Se o IBGE devolver erro ou só o cabeçalho, nada é gravado.
PRESETS = {
    "pam_rio_claro": "t/5457/n6/%d/v/8331,216,214,112,215/p/all/c782/all" % COD_RIO_CLARO,
    "populacao_rio_claro": "t/6579/n6/%d/v/9324/p/all" % COD_RIO_CLARO,
}


def baixar_localidade(pasta_bronze, codigo=COD_RIO_CLARO):
    url = URL_LOCALIDADE % codigo
    dados = baixar_bytes(url)
    json.loads(dados.decode("utf-8"))  # garante que é JSON válido
    saida = Path(pasta_bronze) / "ibge" / ("municipio_%d.json" % codigo)
    return _gravar(saida, dados, "IBGE, API de localidades", url)


def baixar_sidra(pasta_bronze, nome, caminho=None):
    """Baixa uma consulta do SIDRA (`nome` de um preset, ou `caminho` completo da consulta)."""
    caminho = caminho or PRESETS[nome]
    url = URL_SIDRA % caminho
    dados = baixar_bytes(url)
    try:
        linhas = json.loads(dados.decode("utf-8"))
    except ValueError as erro:
        raise RuntimeError("Resposta do SIDRA não é JSON: %s" % dados[:200]) from erro
    if not isinstance(linhas, list) or len(linhas) <= 1:
        raise RuntimeError("SIDRA não devolveu dados para %s: %s" % (caminho, str(linhas)[:200]))
    saida = Path(pasta_bronze) / "ibge" / ("sidra_%s.json" % nome)
    return _gravar(saida, dados, "IBGE, SIDRA, consulta %s" % caminho, url)


def _gravar(saida, dados, fonte, url):
    saida.parent.mkdir(parents=True, exist_ok=True)
    if saida.exists():
        return saida
    saida.write_bytes(dados)
    gravar_procedencia_arquivo(saida, fonte, url, "download automático pela API do IBGE")
    return saida
