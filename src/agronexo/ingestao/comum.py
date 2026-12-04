"""Funções comuns de download e de gravação do dado bruto com procedência."""

import hashlib
import json
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from ..procedencia import registrar_procedencia

AGENTE = "Mozilla/5.0 (compatible; agronexo-estudo/0.1; +https://github.com/vladimirsejas/AGRONEXO)"
RESPONSAVEL = "vladimirsejas"


class ArquivoInexistente(Exception):
    """O servidor respondeu que o arquivo não existe (erro 404)."""


def _abrir(url, timeout):
    """Abre a URL. Fica separada para os testes poderem trocá-la por uma versão falsa."""
    requisicao = Request(url, headers={"User-Agent": AGENTE})
    return urlopen(requisicao, timeout=timeout)


def baixar_para_arquivo(url, destino, tentativas=4, espera_base=5, timeout=180):
    """Baixa `url` para `destino`, gravando primeiro em .part e repetindo falhas transitórias."""
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_name(destino.name + ".part")
    ultimo_erro = None
    for tentativa in range(1, tentativas + 1):
        try:
            with _abrir(url, timeout) as resposta, open(parcial, "wb") as saida:
                shutil.copyfileobj(resposta, saida, 1 << 20)
            parcial.replace(destino)
            return destino
        except HTTPError as erro:
            if erro.code == 404:
                raise ArquivoInexistente(url) from erro
            ultimo_erro = erro
        except (URLError, TimeoutError, OSError) as erro:
            ultimo_erro = erro
        if tentativa < tentativas:
            time.sleep(espera_base * tentativa)
    raise RuntimeError("Falha ao baixar %s após %d tentativas: %s" % (url, tentativas, ultimo_erro))


def baixar_bytes(url, **opcoes):
    """Baixa `url` e devolve o conteúdo em bytes (para páginas e respostas de API pequenas)."""
    import tempfile

    with tempfile.TemporaryDirectory() as pasta:
        caminho = baixar_para_arquivo(url, Path(pasta) / "baixado.tmp", **opcoes)
        return Path(caminho).read_bytes()


def _sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as arquivo:
        for bloco in iter(lambda: arquivo.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def gravar_procedencia_arquivo(arquivo, fonte, url, metodo, confianca="alta", mundo="observado"):
    """Grava ao lado do arquivo um .procedencia.json com fonte, data, método e hash."""
    arquivo = Path(arquivo)
    dados = registrar_procedencia(
        fonte=fonte,
        data_coleta=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        responsavel=RESPONSAVEL,
        metodo=metodo,
        confianca=confianca,
        mundo=mundo,
    )
    dados.update({"url": url, "arquivo": arquivo.name,
                  "tamanho_bytes": arquivo.stat().st_size, "sha256": _sha256(arquivo)})
    lateral = arquivo.with_name(arquivo.name + ".procedencia.json")
    lateral.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
    return lateral
