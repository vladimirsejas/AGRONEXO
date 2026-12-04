"""Importação de arquivos baixados à mão (FNDE, CEAGESP, planilhas da Prefeitura)."""

import shutil
from pathlib import Path

from .comum import gravar_procedencia_arquivo


def importar_arquivo(arquivo, fonte, pasta_bronze, descricao=None, confianca="alta"):
    """Copia `arquivo` para data/bronze/<fonte>/ sem alterá-lo e grava a procedência."""
    origem = Path(arquivo)
    if not origem.is_file():
        raise FileNotFoundError("Arquivo não encontrado: %s" % origem)
    destino = Path(pasta_bronze) / fonte
    destino.mkdir(parents=True, exist_ok=True)
    saida = destino / origem.name
    if saida.exists():
        raise FileExistsError("O bruto nunca é sobrescrito; já existe: %s" % saida)
    shutil.copy2(origem, saida)
    gravar_procedencia_arquivo(
        saida, descricao or fonte, "arquivo local: %s" % origem.name,
        "download manual feito pelo responsável", confianca=confianca)
    return saida
