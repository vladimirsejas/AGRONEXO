"""Clima do INMET: baixa o ZIP anual, guarda só as estações perto de Rio Claro e apaga o ZIP.

O ZIP anual do INMET traz todas as estações automáticas do Brasil e é grande. Para não
encher o disco, o programa extrai apenas as estações dentro do raio escolhido.
"""

import math
import re
import zipfile
from pathlib import Path

from .comum import baixar_para_arquivo, gravar_procedencia_arquivo

URL_ANO = "https://portal.inmet.gov.br/uploads/dadoshistoricos/%d.zip"
RIO_CLARO = (-22.4114, -47.5614)  # latitude, longitude aproximadas do centro
FONTE = "INMET, dados históricos anuais, estações automáticas"


def _numero(texto):
    return float(texto.strip().replace(",", "."))


def ler_cabecalho(conteudo):
    """Lê nome, código, latitude e longitude do cabeçalho de um CSV do INMET."""
    texto = conteudo.decode("latin-1", errors="replace")
    achados = {}
    for chave, padrao in (
        ("nome", r"ESTACAO:;?\s*([^\r\n;]+)"),
        ("codigo", r"CODIGO \(WMO\):;?\s*([^\r\n;]+)"),
        ("latitude", r"LATITUDE:;?\s*(-?[\d.,]+)"),
        ("longitude", r"LONGITUDE:;?\s*(-?[\d.,]+)"),
    ):
        achado = re.search(padrao, texto)
        if not achado:
            return None
        achados[chave] = achado.group(1).strip()
    achados["latitude"] = _numero(achados["latitude"])
    achados["longitude"] = _numero(achados["longitude"])
    return achados


def distancia_km(a, b):
    """Distância em km entre dois pontos (latitude, longitude), pela fórmula de haversine."""
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = (math.sin((la2 - la1) / 2) ** 2
         + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)
    return 6371.0 * 2 * math.asin(math.sqrt(h))


def selecionar_estacoes(caminho_zip, uf="SP", ponto=RIO_CLARO, raio_km=80.0, maximo=3):
    """Devolve as estações do `uf` dentro do raio, da mais próxima para a mais distante."""
    candidatas = []
    with zipfile.ZipFile(caminho_zip) as zf:
        for nome in zf.namelist():
            if not nome.upper().endswith(".CSV") or ("_%s_" % uf.upper()) not in nome.upper():
                continue
            with zf.open(nome) as arquivo:
                cab = ler_cabecalho(arquivo.read(2000))
            if cab is None:
                continue
            dist = distancia_km(ponto, (cab["latitude"], cab["longitude"]))
            if dist <= raio_km:
                candidatas.append((dist, nome, cab))
    candidatas.sort(key=lambda t: t[0])
    return candidatas[:maximo]


def baixar_ano(ano, pasta_bronze, uf="SP", ponto=RIO_CLARO, raio_km=80.0, maximo=3,
               manter_zip=False):
    """Baixa o ano, extrai as estações próximas e devolve a lista de arquivos gravados."""
    destino_ano = Path(pasta_bronze) / "inmet" / str(ano)
    destino_ano.mkdir(parents=True, exist_ok=True)
    url = URL_ANO % ano
    caminho_zip = Path(pasta_bronze) / "inmet" / ("%d.zip" % ano)
    baixar_para_arquivo(url, caminho_zip)
    gravados = []
    try:
        escolhidas = selecionar_estacoes(caminho_zip, uf, ponto, raio_km, maximo)
        with zipfile.ZipFile(caminho_zip) as zf:
            for dist, nome, cab in escolhidas:
                saida = destino_ano / Path(nome).name
                if saida.exists():
                    gravados.append((saida, cab, dist))
                    continue
                with zf.open(nome) as origem, open(saida, "wb") as alvo:
                    alvo.write(origem.read())
                gravar_procedencia_arquivo(
                    saida, FONTE, url,
                    "download do ZIP anual e extração das estações a até %.0f km de Rio Claro" % raio_km)
                gravados.append((saida, cab, dist))
    finally:
        if not manter_zip and caminho_zip.exists():
            caminho_zip.unlink()
    return gravados
