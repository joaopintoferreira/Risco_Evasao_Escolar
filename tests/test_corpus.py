"""F9a: corpus (D7). Bruto/limpo/índice consistentes; limpeza SÓ por remoção; sem e-mails pessoais; regras validadas. Sem rede.

Fundamentação: docs/DECISIONS.md §3ak. Textos sintéticos marcados HIPOTÉTICO.
"""
import csv
import hashlib
import re

import pytest

from src.common.config import ROOT
from src.corpus import build as C
from src.corpus.htmltext import html_to_text

CORPUS = ROOT / "data/corpus"
IDS = ["caped", "dipece", "dipece_canais", "acolhe", "acolhe_estudante", "acolhe_ararangua", "acolhe_urgencia", "manual_estudante", "prae_psicologia", "prae_atend_indiv", "prae_bolsa", "prae_isencao_ru", "prae_guia_pdf", "sig"]
URLS = {"caped": "https://ara.ufsc.br/cts/caped/?lang=pt", "dipece": "https://ara.ufsc.br/cts-dipece/?lang=pt", "dipece_canais": "https://ara.ufsc.br/cts-dipece/outros-canais-de-apoio/?lang=pt",
        "acolhe": "https://acolhe.ufsc.br/", "prae_psicologia": "https://prae.ufsc.br/psicologia/", "prae_atend_indiv": "https://prae.ufsc.br/atendimento-individual/",
        "prae_bolsa": "https://prae.ufsc.br/bolsa-estudantil-ufsc/", "prae_isencao_ru": "https://prae.ufsc.br/isencao-alimentacao/",
        "prae_guia_pdf": "https://piapeprograd.paginas.ufsc.br/files/2024/11/Guia-de-servi%C3%A7os-para-estudantes-2.pdf",
        "acolhe_estudante": "https://acolhe.ufsc.br/acolhe/estudante-graduacao/", "acolhe_ararangua": "https://acolhe.ufsc.br/acolhe/estudante-graduacao/servicos-estudantes-ararangua/", "acolhe_urgencia": "https://acolhe.ufsc.br/acolhe/urgencia-e-emergencia/", "sig": "https://ara.ufsc.br/cts/secretarias-integradas/?lang=pt"}


@pytest.fixture(scope="module")
def index():
    return list(csv.DictReader(open(CORPUS / "corpus_index.csv", encoding="utf-8", newline="")))


def _load(kind, sid):
    return C.split_front_matter((CORPUS / kind / f"{sid}.md").read_text(encoding="utf-8"))


def test_index_has_the_14_sources_and_columns(index):
    assert [r["id"] for r in index] == IDS
    assert list(index[0]) == ["id", "titulo", "setor", "url", "data_acesso", "tipo", "abrangencia", "n_caracteres", "sha256_raw", "sha256_limpo", "limpeza"]
    for r in index:
        if r["id"] in URLS:
            assert r["url"] == URLS[r["id"]]
        assert r["data_acesso"] == "2026-10-26" and r["limpeza"] and int(r["n_caracteres"]) > 100
    assert next(r for r in index if r["id"] == "manual_estudante")["url"].endswith("Manual-do-Estudante-ebook-A5_1.pdf")


def test_hashes_match_downloads_raw_and_clean(index):
    for r in index:
        ext = "pdf" if r["tipo"] == "pdf" else "html"
        assert hashlib.sha256((CORPUS / "downloads" / f"{r['id']}.{ext}").read_bytes()).hexdigest() == r["sha256_raw"]
        meta, body = _load("raw", r["id"])
        assert meta["sha256_raw"] == r["sha256_raw"] and meta["url"] == r["url"] and meta["data_acesso"] == r["data_acesso"] and meta["titulo"]
        cmeta, text = _load("clean", r["id"])
        assert hashlib.sha256(text.encode("utf-8")).hexdigest() == r["sha256_limpo"] and len(text) == int(r["n_caracteres"])


def test_clean_is_subsequence_of_raw_only_removals(index):
    for r in index:
        _, raw = _load("raw", r["id"]); _, clean = _load("clean", r["id"])
        assert C.is_subsequence(C.squash(clean), C.squash(raw)), r["id"]
        assert len(C.squash(clean)) < len(C.squash(raw))


def test_rebuild_is_deterministic(index, tmp_path, monkeypatch):
    before = {r["id"]: (r["sha256_limpo"], int(r["n_caracteres"])) for r in index}
    monkeypatch.setattr(C, "CORPUS", tmp_path); (tmp_path / "raw").mkdir()
    for sid in IDS:
        (tmp_path / "raw" / f"{sid}.md").write_bytes((CORPUS / "raw" / f"{sid}.md").read_bytes())
    rows = C.clean()
    assert {r["id"]: (r["sha256_limpo"], r["n_caracteres"]) for r in rows} == before
    assert (tmp_path / "corpus_index.csv").read_bytes() == (CORPUS / "corpus_index.csv").read_bytes()
    assert (tmp_path / "abrangencia.csv").read_bytes() == (CORPUS / "abrangencia.csv").read_bytes()


def test_no_menu_footer_events_or_personal_emails_in_clean(index):
    for r in index:
        _, t = _load("clean", r["id"])
        assert "Ir para o conteúdo" not in t and "Última atualização do site" not in t and "Desenvolvido com o CMS" not in t and "Eventos futuros" not in t
        assert "English version" not in t and "Facebook Auto Publish" not in t and not C.EMOJI.search(t) and not C.INVISIBLE.search(t)
        for mail in re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", t):
            assert not re.search(r"@(gmail|outlook|hotmail)\.com$", mail), (r["id"], mail)    # nenhuma conta de consumo
            if r["id"] != "prae_guia_pdf":
                assert mail.endswith("@contato.ufsc.br") or mail.endswith("@saude.sc.gov.br") or mail.endswith("@imas.net.br") or mail.endswith("@cepon.org.br"), (r["id"], mail)
    sig = _load("clean", "sig")[1]
    assert "Giane" not in sig and "Weschenfelder" not in sig and "Equipe:" not in sig and "coordenacaoacademica.ara@contato.ufsc.br" in sig and "(48) 3721-6937" in sig
    assert "Me Carla" not in _load("clean", "caped")[1] and "juliana.pires" not in _load("clean", "caped")[1] and "caped.cts@contato.ufsc.br" in _load("clean", "caped")[1]
    assert "dipece.cts@contato.ufsc.br" in _load("clean", "dipece")[1] and "Edital" not in _load("clean", "prae_bolsa")[1].replace("editais-por-programa", "").replace("Editais", "")


def test_unlabeled_emails_removed_and_logged(index):
    bolsa = _load("clean", "prae_bolsa")[1]
    for mail in ("prae@contato.ufsc.br", "psicologia.prae@contato.ufsc.br", "dgme.prae@contato.ufsc.br", "ru@contato.ufsc.br", "dacof.prae@contato.ufsc.br"):
        assert mail not in bolsa and mail in _load("raw", "prae_bolsa")[1]                  # estavam no bruto; saíram do limpo
    lim = {r["id"]: r["limpeza"] for r in index}
    assert "dacof.prae@contato.ufsc.br" in lim["prae_bolsa"] and "DPE: 3721-2707" in bolsa and "Portal de Atendimento Institucional" in bolsa
    assert "psicologia.prae@contato.ufsc.br" in _load("clean", "prae_atend_indiv")[1]        # rotulado no texto («envie email para…»): fica
    assert "cipapp@contato.ufsc.br" in _load("clean", "acolhe")[1]                          # papel decorre de «Contatos» da página: fica (dúvida registada)
    g = _load("clean", "prae_guia_pdf")[1]; graw = _load("raw", "prae_guia_pdf")[1]
    for mail in ("lancaufsc@gmail.com", "cmdpdfloripa@outlook.com", "esni.soares@artecultura.inf.br"):
        assert mail in graw and mail not in g and mail in lim["prae_guia_pdf"]
    assert "piape@contato.ufsc.br" in g and "sapsi@contato.ufsc.br" in g and not re.search(r"(?m)^E-?mails?:?\s*$", g)


def test_guide_pdf_cleaning(index):
    raw = _load("raw", "prae_guia_pdf")[1]; t = _load("clean", "prae_guia_pdf")[1]
    assert raw.count("[página ") == 71 and "[página" not in t
    for name in ("Janaina Santos de Macedo", "Madge Anne Jean Louis", "Ioppi", "Louis Patrício"):
        assert name in raw and name not in t
    assert not re.search(r"(?m)^(3\.5 Serv|Mulher|3\.3 Atendi|Clínicas-Esc|Serv)$", t) and "SUMÁRIO" not in t and "Referências" not in t
    assert t.count("3.1 Serviços Público de Saúde em\nFlorianópolis") == 3                       # só os cabeçalhos reais (pp. 29–31); as etiquetas laterais saíram
    assert t.count("\n5. Bibliotecas\n") == 3                                                    # só os cabeçalhos reais (pp. 61–63)
    assert "\ufeff" not in t and "Canais de Comunicação:" in t and "Clínica Odontológica" in t and "SAPSI" in t and "Escritório Modelo" in t
    lim = next(r["limpeza"] for r in index if r["id"] == "prae_guia_pdf")
    assert "etiquetas laterais" in lim and "números de página" in lim and "sumário" in lim


def test_acolhe_new_sources(index):
    e = _load("clean", "acolhe_estudante")[1]; u = _load("clean", "acolhe_urgencia")[1]
    assert "Apoio pedagógico" in e and "Assistência Estudantil" in e and "servicos-estudantes-ararangua" in e and "Última atualização" not in e
    assert "UPA Araranguá" in u and "(48) 3903 – 1922" in u and "Hospital Regional Deputado Afonso Guizzo" in u
    for name in ("Daywson", "Edinei", "Karin Cristine", "Marcelo Zanchet", "Ivanor", "Maristela", "Elizandra"):
        assert name in _load("raw", "acolhe_urgencia")[1] and name not in u
    assert not re.search(r"(?m)^(Diretor|Diretora|Gerente de [A-Z])", u)


def test_abrangencia_table_and_index_column(index):
    rows = list(csv.DictReader(open(CORPUS / "abrangencia.csv", encoding="utf-8", newline="")))
    assert list(rows[0]) == C.ABRANG_COLS and {r["fonte"] for r in rows} == set(IDS)
    ok = set(C.ABRANG) | {"outro-campus", "nacional"}
    assert all(r["abrangencia_proposta"] in ok and r["certeza"] in ("alta", "a_validar") and r["secao"] for r in rows)
    assert all(r["certeza"] == "alta" for r in rows)                                              # 2026-10-26: os autores decidiram todas as abrangências (DECISIONS §3ak)
    assert {r["fonte"] for r in rows if r["excluir_indice"] == "sim"} == {"prae_guia_pdf"}       # regime de créditos 13–30 fora do índice
    by = {}
    for r in rows:
        by.setdefault(r["fonte"], []).append(r)
    for sid, secs in by.items():                                                                 # início de cada seção existe no limpo, em ordem crescente
        t = _load("clean", sid)[1]
        pos = [re.search(rf"(?m)^{re.escape(x['inicio'])}", t).start() for x in secs]
        assert pos == sorted(pos), sid
    col = {r["id"]: r["abrangencia"] for r in index}
    assert col["dipece"] == col["dipece_canais"] == col["sig"] == "araranguá" and col["manual_estudante"] == col["acolhe"] == col["acolhe_estudante"] == "ufsc-geral"
    assert col["prae_psicologia"] == col["prae_atend_indiv"] == "florianópolis" and col["prae_bolsa"] == col["prae_isencao_ru"] == "ufsc-geral" and col["acolhe_ararangua"] == "misto"
    for sid in ("caped", "acolhe_urgencia", "prae_guia_pdf"):
        assert col[sid] == "misto", sid
    assert {r["abrangencia_proposta"] for r in by["caped"]} == {"araranguá", "nacional"}
    assert {r["abrangencia_proposta"] for r in by["acolhe_urgencia"]} == {"araranguá", "outro-campus", "florianópolis"} and len(by["acolhe_urgencia"]) == 5
    assert {r["abrangencia_proposta"] for r in by["prae_guia_pdf"]} == {"florianópolis", "ufsc-geral"}
    assert all(v in set(C.ABRANG) | {"misto", "a_validar"} for v in col.values())


def test_manual_structure_and_pdf_cleaning(index):
    _, raw = _load("raw", "manual_estudante"); _, t = _load("clean", "manual_estudante")
    assert raw.count("[página ") == 18 and "[página" not in t
    assert all(re.search(rf"(?m)^{n}\. [A-ZÇÃÕÁÉÍÓÚÂÊ“]", t) for n in range(1, 18))                 # as 17 seções numeradas
    for title in ["VALIDAÇÃO DE DISCIPLINAS", "TRANCAMENTO DO CURSO", "FREQUÊNCIA E AUSÊNCIAS", "MOBILIDADE ACADÊMICA", "CHECKLIST DO ESTUDANTE", "PEDIDO DE RECONSIDERAÇÃO E RECURSO"]:
        assert t.count(title) == 1, title                                                     # sem duplicação do sumário nem do cabeçalho corrente
    assert "Sumário" not in t and "Quem devo procurar?" in t and "Coordenação do Curso" in t and "quatro períodos letivos" in t
    for joined in ("terços", "objeto", "componente", "Calendário", "Coordenação", "disciplina", "situações"):
        assert joined in t
    assert not re.search(r"[a-zà-ú]-\n[a-zà-ú]", t)


def test_html_extractor_and_rules_on_synthetic_text():  # HIPOTÉTICO
    title, txt = html_to_text("<html><head><title>T</title><script>x()</script></head><body><h2>Cabeçalho</h2><p>Olá <a href='https://exemplo.invalid/p'>link</a></p>"
                              "<ul><li>um</li><li>dois</li></ul><a href='mailto:a@b.c'>a@b.c</a><style>.x{}</style></body></html>".encode())
    assert title == "T" and "x()" not in txt and ".x{}" not in txt and "## Cabeçalho" in txt and "link (https://exemplo.invalid/p)" in txt and "- um" in txt and "mailto" not in txt
    lines = ["menu", "- item", "## Corpo", "texto", "rodapé", "fim"]
    out, nl, nc = C.apply_rule(lines, {"motivo": "m", "remover_entre": {"desde": "menu", "ate_exclusivo": "## Corpo"}})
    assert out == ["## Corpo", "texto", "rodapé", "fim"] and nl == 2
    out, nl, _ = C.apply_rule(lines, {"motivo": "m", "remover_entre": {"desde": "rodapé", "ate_fim": True}})
    assert out == ["menu", "- item", "## Corpo", "texto"] and nl == 2
    with pytest.raises(C.CorpusError):
        C.apply_rule(lines, {"motivo": "m", "remover_entre": {"desde": "inexistente", "ate_fim": True}})
    with pytest.raises(C.CorpusError):
        C.apply_rule(lines, {"motivo": "m", "remover_linhas": {"comeca_com": "inexistente"}})
    out, _, _ = C.apply_rule(["Equipe:", "Fulano", "x", "Equipe:", "Beltrano", "fim"], {"motivo": "m", "remover_entre": {"desde": "Equipe:", "ate_exclusivo": ["x", "fim"], "todas": True}})
    assert out == ["x", "fim"]
    assert C.is_subsequence("abc", "aXbYc") and not C.is_subsequence("acb", "abc")


def test_spec_rules_all_match_and_every_removal_is_documented(index):
    spec = C.load_spec()
    assert [f["id"] for f in spec["fontes"]] == IDS
    for f in spec["fontes"]:
        assert all(r.get("motivo") for r in (f.get("regras") or []) + (f.get("regras_pagina") or [])) and f["titulo"] and f["setor"] and f["url"].startswith("http")
    for r in index:
        assert "linhas" in r["limpeza"]


def test_acolhe_ararangua_source(index):
    raw = _load("raw", "acolhe_ararangua")[1]; t = _load("clean", "acolhe_ararangua")[1]
    assert "UPA Araranguá" in t and "PIAPE" in t and "caped.cts@contato.ufsc.br" in t and "Hospital Regional Deputado Afonso Guizzo" in t
    for needle in ("Kátia Madruga", "@gmail.com", "E-mial", "contate o E-mail", "WhatsApp-Image", "Última atualização"):
        assert needle in raw and needle not in t, needle
    assert next(r["abrangencia"] for r in index if r["id"] == "acolhe_ararangua") == "misto"   # Emenda E2: seções por serviço (araranguá + florianópolis)
    assert "gmail" in next(r["limpeza"] for r in index if r["id"] == "acolhe_ararangua")
