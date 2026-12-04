"""Preços e volumes do Prohort/Conab: acha os arquivos CSV e XLSX publicados na página e baixa."""

import re
from pathlib import Path
from urllib.parse import unquote, urljoin

from .comum import baixar_bytes, baixar_para_arquivo, gravar_procedencia_arquivo

PAGINA = ("https://www.gov.br/conab/pt-br/atuacao/informacoes-agropecuarias/"
          "hortigranjeiros-prohort/arquivo-de-dados/arquivos-de-dados")
FONTE = "Conab, Prohort, arquivos de dados"


def listar_arquivos(html, base=PAGINA):
    """Extrai da página os links que terminam em .csv ou .xlsx (sem repetir)."""
    achados = re.findall(r'href=["\']([^"\']+\.(?:csv|xlsx))["\']', html, flags=re.IGNORECASE)
    vistos, resultado = set(), []
    for link in achados:
        completo = urljoin(base, link)
        if completo not in vistos:
            vistos.add(completo)
            resultado.append(completo)
    return resultado


def baixar_prohort(pasta_bronze, pagina=PAGINA):
    """Baixa os arquivos novos. Arquivos que já existem são mantidos como estão."""
    html = baixar_bytes(pagina).decode("utf-8", errors="replace")
    links = listar_arquivos(html, pagina)
    if not links:
        raise RuntimeError("Nenhum link .csv ou .xlsx encontrado na página da Conab.")
    destino = Path(pasta_bronze) / "conab_prohort"
    destino.mkdir(parents=True, exist_ok=True)
    gravados = []
    for url in links:
        nome = unquote(url.rsplit("/", 1)[-1])
        saida = destino / nome
        if saida.exists():
            continue
        baixar_para_arquivo(url, saida)
        gravar_procedencia_arquivo(saida, FONTE, url, "download automático a partir da página de arquivos")
        gravados.append(saida)
    return gravados
