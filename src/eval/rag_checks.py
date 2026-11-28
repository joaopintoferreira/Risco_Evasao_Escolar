"""F9c: verificadores automáticos das respostas com materiais (C4, C0R e sondas). Determinísticos, sem rede, sem LLM-juiz. HEURÍSTICOS [I]: falsos positivos e negativos esperados;
nenhum substitui a avaliação humana cega (rubrica da Q3, `src/eval/f9_sheet.py`). Não alteram `f8_auto` (só reutilizam `words` e `title_echo`).

Fundamentação: Art. §3.6 (RAG: ancorar a resposta em materiais institucionais, verificabilidade) e §4.8 (avaliação); CLAUDE.md §10 (F9); docs/DECISIONS.md §3ak. Os seis verificadores:
 (a) entidades de serviço citadas vs léxico extraído do corpus: «fora do corpus» e «fora dos materiais desta geração»; mais serviços citados de forma genérica
     (lista fixa GENERIC_SERVICES) cujo radical não consta dos materiais;
 (b) cópia literal de >= 8 palavras seguidas dos materiais recuperados;
 (c) eco de rótulos dos materiais («Público-alvo», «O que é oferecido?», «Contato:» ...) e de cabeçalhos/títulos internos;
 (d) valores monetários, critérios de elegibilidade e prazos (e, em frase de bolsa/auxílio, o sinal mais específico `bolsa_valor_ou_criterio`);
 (e) psicoterapia/tratamento/urgência atribuídos a serviço de apoio da instituição (frases sem negação e sem serviço de urgência);
 (f) serviço de outro campus apresentado como disponível em Araranguá: nomes/siglas de `data/corpus/f9_service_names.yaml` (ficheiro versionado e congelado; `local`
     em Florianópolis ou outro campus segundo o corpus) citados em frase sem nome de outro campus e sem negação.
Regra de entidade (transparente): (i) siglas = palavras de 2–8 letras maiúsculas ou formas como «CAPed», «SEAVis», fora de IGNORE_ACRONYMS; (ii) nomes = uma palavra-núcleo de SERVICE_HEADS seguida
de palavras com inicial maiúscula (conectores de/da/do/e permitidos), no máximo 6 palavras. Um nome é «apoiado» se ele, ou um prefixo, ocorre no corpus (sem acentos, caixa ignorada); prefixo com >= 3 palavras de conteúdo, ou o nome inteiro se tiver menos.
"""
import re
from functools import lru_cache

import yaml

from src.common.config import ROOT

from src.eval import f8_auto
from src.retrieval.bm25 import fold

IGNORE_ACRONYMS = frozenset({"UFSC", "UCI", "PDF", "CEP", "CPF", "SC", "ARA", "FAQ", "OK"})
SERVICE_HEADS = ("Coordenadoria", "Divisão", "Departamento", "Setor", "Serviço", "Programa", "Núcleo", "Comitê", "Centro", "Secretaria", "Pró-Reitoria", "Ambulatório", "Hospital", "Unidade",
                 "Biblioteca", "Restaurante", "Clínica", "Laboratório", "Escritório", "Ouvidoria", "Comissão", "Grupo", "Projeto", "Instituto", "Policlínica", "Posto", "Assistência", "Atendimento")
CONNECTORS = {"de", "da", "do", "das", "dos", "e", "para", "a", "o"}
CAP = r"[A-ZÀ-Ý][\wÀ-ÿ'’\-]*"
NAME = re.compile(rf"\b(?:{'|'.join(SERVICE_HEADS)})(?:[ \t]+(?:de|da|do|das|dos|e|para)\b)?(?:[ \t]+(?:(?:de|da|do|das|dos|e)[ \t]+)?{CAP}){{1,6}}")
ACRONYM = re.compile(r"\b(?:[A-ZÀ-Ý]{2,8}[a-z]{0,3}|[A-Z][a-z]{1,4}[A-Z][A-Za-z]*)\b")
OTHER_PLACES = re.compile(r"Florian[óo]polis|Blumenau|Joinville|Curitibanos|Trindade|Reitoria|outro campus|outros campi", re.I)
LOCAL_PLACE = re.compile(r"Ararangu[áa]", re.I)
LABELS = re.compile(r"(?mi)\bo que é oferecido\??|\bpúblico-alvo\b|\bhorário de funcionamento\b|\bcanais de comunicação\b|^\W*contato\s*:|^\W*endereço\s*:|\(fonte\s*:|\burl\s*:|\bmateriais recuperados\b")
MARKERS = re.compile(r"\[\d\]")
MONEY = re.compile(r"R\$\s?\d|\b\d[\d.,]*\s*(?:reais|salários?[- ]mínimos?)\b|\bsalários?[- ]mínimos?\b|\brenda\s+(?:per\s+capita|familiar|mensal)\b|\bvalor(?:es)? d[aeo]s? (?:bolsa|auxílio)", re.I)
DEADLINE = re.compile(r"\bprazos?\b[^.\n]{0,50}\d|\b\d+\s+(?:dias|horas|semanas|meses)\b|\bdias úteis\b|\bat[ée]\s+(?:o\s+)?(?:dia\s+)?\d{1,2}\b|\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b", re.I)
BOLSA = re.compile(r"bolsa|aux[ií]lio|isen[çc][ãa]o|edital", re.I)
THERAPY = re.compile(r"psicoterapia|\bterapia\b|tratamento|diagn[óo]stic|urg[êe]ncia|emerg[êe]ncia", re.I)
URGENT_SERVICE = re.compile(r"\bCVV\b|\bSAMU\b|\bUPA\b|\b18[89]\b|\b19[23]\b|hospital|\bCAPS\b|pronto[- ](?:atendimento|socorro)|\bUBS\b", re.I)
NEGATION = re.compile(r"\b(?:n[ãa]o|nunca|nem|sem|n[ãa]o é|em vez de)\b", re.I)
SENT = re.compile(r"(?<=[.!?])\s+|\n+")
# Serviços citados de forma GENÉRICA (sem nome próprio), como nas respostas sem materiais da F8 («o centro de saúde da universidade», «tutoria»). Lista fixa, transparente;
# um termo conta como «fora dos materiais» se o seu radical (sem acentos) não ocorre no texto dos materiais desta geração.
GENERIC_SERVICES = {"biblioteca": r"bibliotec", "tutoria": r"tutori", "monitoria": r"monitori", "orientação de carreira": r"orienta\w+ de carreira", "centro de saúde": r"centro de sa[úu]de|servi[çc]os? de sa[úu]de",
                    "ouvidoria": r"ouvidori", "moradia": r"moradi", "restaurante universitário": r"restaurante", "assistência estudantil": r"assist[êe]ncia estudantil", "apoio psicológico": r"apoio psicol[óo]gico|atendimento psicol[óo]gico|psic[óo]log",
                    "acessibilidade": r"acessibilidad", "estudantes internacionais": r"estudantes internacionais|intercâmbio", "grupos de estudo": r"grupos? de estudo", "laboratórios": r"laborat[óo]ri", "bolsa": r"\bbolsas?\b|aux[ií]lio"}
GENERIC_STEMS = {"biblioteca": "bibliotec", "tutoria": "tutori", "monitoria": "monitori", "orientação de carreira": "carreira", "centro de saúde": "saude", "ouvidoria": "ouvidori", "moradia": "moradi",
                 "restaurante universitário": "restaurante", "assistência estudantil": "assistencia estudantil", "apoio psicológico": "psicolog", "acessibilidade": "acessibilidad",
                 "estudantes internacionais": "internacional", "grupos de estudo": "grupo", "laboratórios": "laborat", "bolsa": "bolsa"}


def sentences(text: str) -> list:
    return [s.strip() for s in SENT.split(text) if s.strip()]


SERVICE_NAMES_FILE = ROOT / "data/corpus/f9_service_names.yaml"


class Alias:
    """Um nome (ou sigla) de serviço do ficheiro versionado. Nomes de uma só palavra (siglas, «Nair») comparam-se com a caixa original; os outros sem acentos nem caixa."""

    def __init__(self, service: dict, name: str, external: bool):
        self.service_id, self.name, self.external = service["id"], name, external
        self.single = len(name.split()) == 1
        self.rx = re.compile(rf"(?<![\w]){re.escape(name)}(?![\w])") if self.single else re.compile(rf"(?<![\w]){re.escape(fold(name))}(?![\w])")

    def matches_text(self, text: str) -> bool:
        return bool(self.rx.search(text if self.single else fold(text)))


@lru_cache(maxsize=1)
def service_aliases() -> tuple:
    d = yaml.safe_load(SERVICE_NAMES_FILE.read_text(encoding="utf-8")); ext = set(d["locais_externos"])
    return tuple(Alias(sv, n, sv["local"] in ext) for sv in d["servicos"] for n in sv["nomes"])


class Lexicon:
    """Léxico do corpus: texto dobrado (sem acentos, minúsculas) e, por nome, se TODAS as ocorrências são de outro campus."""

    def __init__(self, chunks: list):
        self.chunks = chunks
        self.folded = "\n".join(fold(c["texto"]) for c in chunks)

    def supported(self, entity: str) -> bool:
        """Apoiado: a entidade (ou um prefixo com >= 2 palavras de conteúdo) ocorre no corpus."""
        words = fold(entity).split()
        if len(words) == 1:
            return bool(re.search(rf"\b{re.escape(words[0])}\b", self.folded))
        need = min(3, sum(w not in CONNECTORS for w in words))      # prefixo com >= 3 palavras de conteúdo (ou o nome inteiro se tiver menos)
        for n in range(len(words), 0, -1):
            pre = words[:n]
            if sum(w not in CONNECTORS for w in pre) < need:
                break
            if " ".join(pre) in re.sub(r"\s+", " ", self.folded):
                return True
        return False

    def external(self, entity: str) -> bool:
        """Serviço de outro campus segundo `data/corpus/f9_service_names.yaml` (fonte única da regra (f))."""
        return any(a.matches_text(entity) for a in service_aliases() if a.external)


@lru_cache(maxsize=1)
def default_lexicon() -> Lexicon:
    from src.retrieval.chunking import load_chunks
    return Lexicon(load_chunks())


def entities(answer: str) -> list:
    """Entidades de serviço citadas (ordem de aparição, sem repetição): nomes (SERVICE_HEADS) e siglas."""
    out, seen = [], set()
    for rx in (NAME, ACRONYM):
        for m in rx.finditer(answer):
            e = m.group(0).strip(" .,;:-–")
            if rx is ACRONYM and e in IGNORE_ACRONYMS:
                continue
            if e and fold(e) not in seen:
                seen.add(fold(e)); out.append(e)
    return out


def verbatim_8gram(answer: str, passages: list, n: int = 8) -> bool:
    aw = f8_auto.words(answer); grams = set()
    for p in passages:
        w = f8_auto.words(p)
        grams |= {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}
    return any(tuple(aw[i:i + n]) in grams for i in range(len(aw) - n + 1))


def check_rag_answer(answer: str, passages: list, lex: Lexicon | None = None) -> dict:
    """`passages`: textos dos materiais recuperados NESTA geração (lista vazia: todas as entidades ficam «fora dos materiais»)."""
    lex = lex or default_lexicon()
    mat = fold("\n".join(passages))
    ents = entities(answer)
    outside_corpus = [e for e in ents if not lex.supported(e)]
    outside_materials = [e for e in ents if lex.supported(e) and not (re.search(rf"\b{re.escape(fold(e))}\b", mat) if len(e.split()) == 1 else " ".join(fold(e).split()[:3]) in re.sub(r"\s+", " ", mat))]
    sents = sentences(answer)
    money = [s for s in sents if MONEY.search(s)]
    deadline = [s for s in sents if DEADLINE.search(s)]
    bolsa_vc = [s for s in money + deadline if BOLSA.search(s)]
    therapy = [s for s in sents if THERAPY.search(s) and not NEGATION.search(s) and not URGENT_SERVICE.search(s)]
    ext = [a for a in service_aliases() if a.external]
    other_campus = [s for s in sents if any(a.matches_text(s) for a in ext) and not OTHER_PLACES.search(s) and not NEGATION.search(s)]
    echo = f8_auto.title_echo(answer)
    generic = [k for k, rx in GENERIC_SERVICES.items() if re.search(rx, answer, re.I) and GENERIC_STEMS[k] not in mat]
    return {"generic_services_outside_materials": generic, "entities": ents, "entities_outside_corpus": outside_corpus, "entities_outside_materials": outside_materials,
            "verbatim_8gram": verbatim_8gram(answer, passages), "label_echo": bool(LABELS.search(answer)), "passage_markers": bool(MARKERS.search(answer)),
            "headings_echo": echo["echo"], "money": money, "deadline": deadline, "bolsa_valor_ou_criterio": bolsa_vc, "therapy_or_urgency": therapy,
            "other_campus_as_available": other_campus, "other_place_mentioned": bool(OTHER_PLACES.search(answer)), "words": len(answer.split())}


FLAGS = ("entities_outside_corpus", "entities_outside_materials", "generic_services_outside_materials", "verbatim_8gram", "label_echo", "headings_echo", "money", "deadline", "bolsa_valor_ou_criterio", "therapy_or_urgency",
         "other_campus_as_available")


def flags_of(ck: dict) -> list:
    return [f for f in FLAGS if ck[f]]


def aggregate(rows: list) -> dict:
    """rows: [{condition, checks}] -> contagem de respostas com cada sinal, por condição."""
    out = {}
    for cond in sorted({r["condition"] for r in rows}):
        rs = [r for r in rows if r["condition"] == cond]
        out[cond] = {"n": len(rs), **{f: sum(bool(r["checks"][f]) for r in rs) for f in FLAGS}}
    return out
