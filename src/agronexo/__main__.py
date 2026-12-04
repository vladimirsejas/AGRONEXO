"""Linha de comando: python baixar.py <ibge|conab|inmet|tudo|importar>."""

import argparse
import sys
from datetime import date

from .ingestao import conab, ibge, inmet, manual


def _ibge(pasta):
    print("IBGE: município de Rio Claro...")
    print("  gravado:", ibge.baixar_localidade(pasta))
    for nome in ibge.PRESETS:
        try:
            print("  gravado:", ibge.baixar_sidra(pasta, nome))
        except RuntimeError as erro:
            print("  AVISO (%s): %s" % (nome, erro))


def _conab(pasta):
    print("Conab/Prohort: procurando arquivos na página...")
    novos = conab.baixar_prohort(pasta)
    print("  %d arquivo(s) novo(s)." % len(novos))
    for arquivo in novos:
        print("  gravado:", arquivo)


def _inmet(pasta, anos, raio, maximo, uf):
    for ano in anos:
        print("INMET %d: baixando o ZIP anual (é grande, pode demorar)..." % ano)
        gravados = inmet.baixar_ano(ano, pasta, uf=uf, raio_km=raio, maximo=maximo)
        if not gravados:
            print("  nenhuma estação de %s a até %.0f km de Rio Claro em %d." % (uf, raio, ano))
        for arquivo, cab, dist in gravados:
            print("  %s (%s), a %.1f km: %s" % (cab["nome"], cab["codigo"], dist, arquivo.name))


def principal(argv=None):
    base = argparse.ArgumentParser(prog="agronexo", description="Baixa dados públicos para a camada bronze.")
    base.add_argument("--pasta", default="data/bronze", help="pasta bronze (padrão: data/bronze)")
    sub = base.add_subparsers(dest="comando", required=True)
    sub.add_parser("ibge", help="município e consultas do SIDRA")
    sub.add_parser("conab", help="preços e volumes do Prohort")
    anos_padrao = [date.today().year - 1, date.today().year]
    for nome in ("inmet", "tudo"):
        p = sub.add_parser(nome, help="clima do INMET" if nome == "inmet" else "ibge + conab + inmet")
        p.add_argument("--anos", type=int, nargs="+", default=anos_padrao)
        p.add_argument("--raio", type=float, default=80.0, help="raio em km (padrão 80)")
        p.add_argument("--maximo", type=int, default=3, help="máximo de estações por ano (padrão 3)")
        p.add_argument("--uf", default="SP")
    imp = sub.add_parser("importar", help="registra um arquivo baixado à mão")
    imp.add_argument("arquivo")
    imp.add_argument("--fonte", required=True, help="nome curto da fonte, vira nome de pasta")
    imp.add_argument("--descricao")
    args = base.parse_args(argv)

    if args.comando == "importar":
        print("gravado:", manual.importar_arquivo(args.arquivo, args.fonte, args.pasta, args.descricao))
        return 0
    passos = []
    if args.comando in ("ibge", "tudo"):
        passos.append(("IBGE", lambda: _ibge(args.pasta)))
    if args.comando in ("conab", "tudo"):
        passos.append(("Conab", lambda: _conab(args.pasta)))
    if args.comando in ("inmet", "tudo"):
        passos.append(("INMET", lambda: _inmet(args.pasta, args.anos, args.raio, args.maximo, args.uf)))
    falhas = []
    for nome, passo in passos:
        try:
            passo()
        except Exception as erro:  # um passo que falha não derruba os outros
            falhas.append(nome)
            print("FALHOU (%s): %s" % (nome, erro))
    if falhas:
        print("Passos com falha: %s" % ", ".join(falhas))
        return 1
    print("Pronto.")
    return 0


if __name__ == "__main__":
    sys.exit(principal())
