"""Testes da ingestão com downloads FALSOS: nada aqui acessa a internet."""

import io
import json
import zipfile
from urllib.error import HTTPError

import pytest

from agronexo.ingestao import comum, conab, ibge, inmet, manual


class RespostaFalsa(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()


def falsa(mapa):
    """Cria um substituto de comum._abrir que responde com os bytes de `mapa[url]`."""
    chamadas = []

    def _abrir(url, timeout):
        chamadas.append(url)
        if url not in mapa:
            raise HTTPError(url, 404, "nao existe", {}, None)
        return RespostaFalsa(mapa[url])

    _abrir.chamadas = chamadas
    return _abrir


def csv_inmet(nome, codigo, lat, lon):
    texto = (
        "REGIAO:;SE\nUF:;SP\nESTACAO:;%s\nCODIGO (WMO):;%s\nLATITUDE:;%s\nLONGITUDE:;%s\n"
        "ALTITUDE:;600\nDATA DE FUNDACAO:;01/01/10\n"
        "Data;Hora UTC;PRECIPITACAO TOTAL, HORARIO (mm)\n2025/01/01;0000 UTC;0,0\n"
    ) % (nome, codigo, lat, lon)
    return texto.encode("latin-1")


def zip_inmet():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("INMET_SE_SP_A001_PERTO_01-01-2025_A_31-12-2025.CSV",
                    csv_inmet("PERTO", "A001", "-22,40", "-47,50"))  # a ~ 10 km
        zf.writestr("INMET_SE_SP_A002_MEIO_01-01-2025_A_31-12-2025.CSV",
                    csv_inmet("MEIO", "A002", "-22,00", "-47,90"))  # a ~ 60 km
        zf.writestr("INMET_SE_SP_A003_LONGE_01-01-2025_A_31-12-2025.CSV",
                    csv_inmet("LONGE", "A003", "-23,55", "-46,63"))  # São Paulo, > 150 km
        zf.writestr("INMET_CO_DF_A004_OUTRA_01-01-2025_A_31-12-2025.CSV",
                    csv_inmet("OUTRA", "A004", "-22,41", "-47,56"))  # outra UF: ignorada
    return buf.getvalue()


def test_cabecalho_com_virgula_e_ponto():
    assert inmet.ler_cabecalho(csv_inmet("X", "A9", "-22,5", "-47,5"))["latitude"] == -22.5
    assert inmet.ler_cabecalho(csv_inmet("X", "A9", "-22.5", "-47.5"))["longitude"] == -47.5
    assert inmet.ler_cabecalho(b"lixo sem cabecalho") is None


def test_distancia_conhecida():
    assert inmet.distancia_km(inmet.RIO_CLARO, inmet.RIO_CLARO) == pytest.approx(0, abs=1e-6)
    sp = inmet.distancia_km(inmet.RIO_CLARO, (-23.55, -46.63))
    assert 140 < sp < 190


def test_inmet_extrai_so_estacoes_proximas_e_apaga_o_zip(tmp_path, monkeypatch):
    monkeypatch.setattr(comum, "_abrir", falsa({inmet.URL_ANO % 2025: zip_inmet()}))
    gravados = inmet.baixar_ano(2025, tmp_path, raio_km=80, maximo=3)
    nomes = [a.name for a, cab, dist in gravados]
    assert nomes == ["INMET_SE_SP_A001_PERTO_01-01-2025_A_31-12-2025.CSV",
                     "INMET_SE_SP_A002_MEIO_01-01-2025_A_31-12-2025.CSV"]
    assert not (tmp_path / "inmet" / "2025.zip").exists()
    lateral = tmp_path / "inmet" / "2025" / (nomes[0] + ".procedencia.json")
    prov = json.loads(lateral.read_text(encoding="utf-8"))
    assert prov["mundo"] == "observado" and len(prov["sha256"]) == 64


def test_inmet_respeita_maximo(tmp_path, monkeypatch):
    monkeypatch.setattr(comum, "_abrir", falsa({inmet.URL_ANO % 2025: zip_inmet()}))
    gravados = inmet.baixar_ano(2025, tmp_path, raio_km=80, maximo=1)
    assert len(gravados) == 1 and gravados[0][1]["codigo"] == "A001"


def test_ano_inexistente_da_erro_claro(tmp_path, monkeypatch):
    monkeypatch.setattr(comum, "_abrir", falsa({}))
    with pytest.raises(comum.ArquivoInexistente):
        inmet.baixar_ano(1999, tmp_path)


def test_ibge_localidade(tmp_path, monkeypatch):
    corpo = json.dumps({"id": 3543907, "nome": "Rio Claro"}).encode()
    monkeypatch.setattr(comum, "_abrir", falsa({ibge.URL_LOCALIDADE % 3543907: corpo}))
    saida = ibge.baixar_localidade(tmp_path)
    assert json.loads(saida.read_text(encoding="utf-8"))["nome"] == "Rio Claro"
    assert saida.with_name(saida.name + ".procedencia.json").exists()


def test_sidra_so_com_cabecalho_nao_grava(tmp_path, monkeypatch):
    url = ibge.URL_SIDRA % "t/1/n6/1"
    monkeypatch.setattr(comum, "_abrir", falsa({url: json.dumps([{"NC": "Nível"}]).encode()}))
    with pytest.raises(RuntimeError):
        ibge.baixar_sidra(tmp_path, "teste", caminho="t/1/n6/1")
    assert not (tmp_path / "ibge" / "sidra_teste.json").exists()


def test_sidra_com_dados_grava(tmp_path, monkeypatch):
    url = ibge.URL_SIDRA % "t/1/n6/1"
    dados = json.dumps([{"NC": "Nível"}, {"V": "10"}]).encode()
    monkeypatch.setattr(comum, "_abrir", falsa({url: dados}))
    assert ibge.baixar_sidra(tmp_path, "teste", caminho="t/1/n6/1").exists()


def test_conab_lista_links_sem_repetir():
    html = ('<a href="/x/precos_diarios_1.csv">a</a> <a href="/x/Prohort_set.xlsx">b</a> '
            '<a href="/x/precos_diarios_1.csv">c</a> <a href="/x/relatorio.pdf">d</a>')
    links = conab.listar_arquivos(html, "https://exemplo.gov.br/pagina")
    assert links == ["https://exemplo.gov.br/x/precos_diarios_1.csv",
                     "https://exemplo.gov.br/x/Prohort_set.xlsx"]


def test_conab_baixa_novos_e_pula_existentes(tmp_path, monkeypatch):
    base = "https://exemplo.gov.br/x/"
    html = ('<a href="%sa.csv">a</a><a href="%sb.xlsx">b</a>' % (base, base)).encode()
    mapa = {"https://exemplo.gov.br/pagina": html, base + "a.csv": b"x;y\n1;2\n",
            base + "b.xlsx": b"PK-falso"}
    abrir = falsa(mapa)
    monkeypatch.setattr(comum, "_abrir", abrir)
    primeiro = conab.baixar_prohort(tmp_path, pagina="https://exemplo.gov.br/pagina")
    assert sorted(p.name for p in primeiro) == ["a.csv", "b.xlsx"]
    segundo = conab.baixar_prohort(tmp_path, pagina="https://exemplo.gov.br/pagina")
    assert segundo == []


def test_conab_sem_links_da_erro(tmp_path, monkeypatch):
    monkeypatch.setattr(comum, "_abrir", falsa({"https://e.gov.br/p": b"<html>nada</html>"}))
    with pytest.raises(RuntimeError):
        conab.baixar_prohort(tmp_path, pagina="https://e.gov.br/p")


def test_importar_manual_copia_sem_alterar_e_nao_sobrescreve(tmp_path):
    origem = tmp_path / "pnae_af.xlsx"
    origem.write_bytes(b"conteudo original")
    bronze = tmp_path / "bronze"
    saida = manual.importar_arquivo(origem, "fnde_pnae_af", bronze)
    assert saida.read_bytes() == b"conteudo original"
    prov = json.loads(saida.with_name(saida.name + ".procedencia.json").read_text(encoding="utf-8"))
    assert "manual" in prov["metodo"]
    with pytest.raises(FileExistsError):
        manual.importar_arquivo(origem, "fnde_pnae_af", bronze)


def test_falha_transitoria_tenta_de_novo(tmp_path, monkeypatch):
    tentativas = []

    def _abrir(url, timeout):
        tentativas.append(1)
        if len(tentativas) < 3:
            raise OSError("queda de conexão")
        return RespostaFalsa(b"ok")

    monkeypatch.setattr(comum, "_abrir", _abrir)
    comum.baixar_para_arquivo("https://e.gov.br/a", tmp_path / "a.bin", espera_base=0)
    assert len(tentativas) == 3 and (tmp_path / "a.bin").read_bytes() == b"ok"
    assert not (tmp_path / "a.bin.part").exists()
