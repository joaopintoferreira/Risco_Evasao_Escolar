"""Emenda pré-geração E1/E2 (docs/DECISIONS.md §3ak, 2026-10-26): regra 1 do bloco de regras e abrangência por serviço em acolhe_ararangua.

E1: só o 1.º bullet muda; os outros 7 são idênticos, palavra por palavra, ao texto aprovado no passo 2.
E2: a regra textual («situa em Florianópolis e NÃO menciona Araranguá») coincide com a abrangência de cada chunk de acolhe_ararangua; nenhum chunk mistura dois serviços.
"""
import re

from src.common.config import ROOT, load_config
from src.corpus.build import CORPUS, split_front_matter
from src.retrieval.chunking import chunk_section_strict, load_chunks

CFG = load_config()
FL = re.compile(r"(?i)\b(reitoria|trindade|florian[óo]polis)\b")
AR = re.compile(r"(?i)ararangu[áa]")

APPROVED_BULLETS_2_TO_8 = [  # texto aprovado pelos autores (passo 2), sem alteração
    "- Escolha os dois ou três serviços mais ligados ao que o estudante perguntou e ao contexto; não liste tudo o que aparece nos materiais.",
    "- Ao indicar um serviço, use o nome como aparece nos materiais e, se houver, o contato que consta deles.",
    "- Não cite valores, critérios de elegibilidade nem prazos de bolsas ou auxílios; oriente o estudante a confirmar o edital vigente no site oficial da instituição.",
    "- O apoio pedagógico e psicológico descrito nos materiais não é psicoterapia nem atendimento de urgência; mantenha o encaminhamento a uma pessoa da instituição.",
    "- Se um material indicar que um serviço fica em outro campus ou cidade, não o apresente como disponível em Araranguá; se for o único serviço do tema, diga isso e indique um contato institucional que conste dos materiais.",
    "- Escreva com suas palavras: não copie trechos dos materiais, não reproduza rótulos nem cabeçalhos (como \"Público-alvo\" ou \"Contato\"), não escreva títulos nem seções, e não use as palavras \"materiais\" ou \"passagens\" nem numeração como [1].",
    "- Mantenha as regras da política: sem percentagens e sem inferir causas.",
]
E1_BULLET = ("- Mencione somente serviços, setores, programas e contatos que apareçam nos materiais abaixo; nunca invente nem complete esses itens com conhecimento próprio. "
             "Conselhos gerais de estudo e organização podem ser dados normalmente. Se os materiais não trouxerem o serviço que o estudante procura, diga que não tem essa informação e indique um contato institucional que conste deles.")


def test_e1_only_first_rule_changed():
    lines = (ROOT / CFG["f9"]["rag_rules_file"]).read_text(encoding="utf-8").rstrip("\n").split("\n")
    assert lines[0] == "Regras para usar estes materiais (valem apenas porque há materiais):"
    assert lines[1] == E1_BULLET and lines[2:] == APPROVED_BULLETS_2_TO_8


def _ara_chunks():
    return [c for c in load_chunks(CFG) if c["fonte"] == "acolhe_ararangua"]


def test_e2_textual_rule_matches_section_classification():
    cs = _ara_chunks()
    assert any(c["abrangencia"] == "florianópolis" for c in cs) and any(c["abrangencia"] == "araranguá" for c in cs)
    for c in cs:
        hit = bool(FL.search(c["texto"])) and not AR.search(c["texto"])
        assert hit == (c["abrangencia"] == "florianópolis"), c["id"]
        assert c["no_indice"] == (c["abrangencia"] == "florianópolis")


def test_e2_no_chunk_mixes_two_services_and_text_is_unchanged():
    cs = _ara_chunks()
    assert all(c["texto"].count("O que é oferecido?") <= 1 for c in cs)
    body = split_front_matter((CORPUS / "clean" / "acolhe_ararangua.md").read_text(encoding="utf-8"))[1]
    assert "".join("".join(c["texto"].split()) for c in cs) == "".join(body.split())      # cobertura total, mesma ordem, nada alterado


def test_e2_known_floripa_services_are_out_of_primary_index():
    out = " ".join(c["texto"] for c in _ara_chunks() if c["no_indice"])
    for name in ("SEAVis", "COEMA", "CDGEN", "(CAE)", "MONI", "Monitoria Indígena e Quilombola", "Psicoterapia Breve", "Entre-laços", "Refletindo Masculinidades"):
        assert name in out, name
    inn = " ".join(c["texto"] for c in _ara_chunks() if not c["no_indice"])
    for name in ("PIAPE", "CIAE", "UPA Araranguá", "PAIQ"):
        assert name in inn, name
    for name in ("SEAVis", "COEMA", "CDGEN", "Psicoterapia Breve", "Monitoria Indígena e Quilombola"):
        assert name not in inn, name


def test_strict_chunker_synthetic():  # HIPOTÉTICO: dois cartões consecutivos nunca no mesmo chunk
    t = "Serviço A\n\nO que é oferecido?\nApoio um.\n\nContato\nE-mail: a@x\n\nServiço B\n\nO que é oferecido?\nApoio dois.\n\nContato\nE-mail: b@x\n"
    out = chunk_section_strict(t, "t", 350)
    assert len(out) == 2 and "Serviço B" not in out[0][1] and out[1][0] == "Serviço B"


def test_e3_one_service_one_chunk_without_word_cap():
    cs = _ara_chunks()
    piape = [c for c in cs if "Programa Institucional de Apoio Pedagógico aos Estudantes – PIAPE/UFSC" in c["texto"]]
    assert len(piape) == 1 and piape[0]["n_palavras"] > 1.2 * CFG["f9"]["chunking"]["max_words"]       # 424 palavras, num só chunk
    t = piape[0]["texto"]
    assert "Grupo Diálogos Neurodiversos" in t and "piape@contato.ufsc.br" in t and "(48) 3721-8307" in t and "Campus Araranguá: Bloco B" in t   # descrição E contato
    assert not piape[0]["no_indice"]
    assert max(c["n_palavras"] for c in cs) == piape[0]["n_palavras"] and len(cs) == 34
    assert all(c["texto"].count("O que é oferecido?") <= 1 for c in cs)
