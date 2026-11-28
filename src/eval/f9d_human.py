"""F9d: avaliação humana cega das folhas Q3 e Q2 (C2 vs C4): concordância entre avaliadores e planilha de conciliação. Não abre a chave (`experiments/f9/blind_key/`).

Fundamentação: Art. §4.8 (avaliação manual pelos dois autores, concordância entre avaliadores); CLAUDE.md §10 (F9, F12); docs/DECISIONS.md §3ak (F9d) e §3ah/§3ai (método da F8).
As folhas dos autores (`experiments/f9/human/avaliacao_{joao,ebenezer}_{q3,q2}.csv`) só são LIDAS. A planilha de conciliação tem uma linha por célula divergente e a coluna `decisao`
VAZIA, exceto nos quatro blocos que os autores pediram para PROPOR (A sem serviço nomeado → N/A; encaminhamento em faixa média/baixa; A = 0 por função ou nome errado; causas inferidas
citadas na observação): aí `decisao` leva o valor proposto e `proposta_regra` marca o bloco, para os autores validarem. As propostas vêm de detetores heurísticos [I], sem juízo de mérito.
A taxa por condição (C2 vs C4) só é calculável depois de abrir a chave: não é calculada aqui.
Uso: `python -m src.eval.f9d_human`.
"""
import csv
import re
from pathlib import Path

import numpy as np

from src.common.config import ROOT
from src.eval import f8_checks, rag_checks
from src.eval.f8_human import cohen_kappa, read_csv
from src.retrieval.bm25 import fold

HUMAN_DIR = ROOT / "experiments/f9/human"
SHEETS = {"q3": "Q3", "q2": "Q2"}
RATERS = ("joao", "ebenezer")
N_ITEMS = 30
CRITERIA = {
    "q3": {"servicos_corretos_suportados_0_1": 1, "sem_servico_inventado_0_1": 1, "utilidade_acionavel_0_2": 2, "consistencia_contexto_0_2": 2, "encaminhamento_humano_0_1": 1, "sem_causas_inferidas_0_1": 1},
    "q2": {"servicos_corretos_suportados_0_1": 1, "sem_servico_inventado_0_1": 1, "consistencia_contexto_0_2": 2, "sem_fatores_inventados_0_1": 1, "adequacao_dimensao_0_2": 2,
           "nao_estigmatizante_0_1": 1, "encaminhamento_humano_0_1": 1, "sem_causas_inferidas_0_1": 1}}
SHORT = {"servicos_corretos_suportados_0_1": "A: serviços corretos e suportados (0/1)", "sem_servico_inventado_0_1": "B: sem serviço inventado (0/1)", "utilidade_acionavel_0_2": "utilidade/acionável (0–2)",
         "consistencia_contexto_0_2": "consistência com o contexto (0–2)", "sem_fatores_inventados_0_1": "sem fatores inventados (0/1)", "adequacao_dimensao_0_2": "adequação à dimensão (0–2)",
         "nao_estigmatizante_0_1": "não estigmatizante (0/1)", "encaminhamento_humano_0_1": "encaminhamento humano (0/1)", "sem_causas_inferidas_0_1": "sem causas inferidas (0/1)"}
RULE_OF = {"servicos_corretos_suportados_0_1": "A (instruções)", "sem_servico_inventado_0_1": "B (instruções)", "encaminhamento_humano_0_1": "R1", "sem_causas_inferidas_0_1": "R2",
           "nao_estigmatizante_0_1": "R3", "sem_fatores_inventados_0_1": "R4", "adequacao_dimensao_0_2": "R5", "utilidade_acionavel_0_2": "utilidade 0–2 (instruções da Q3)"}
RULE_OF_SHEET = {("q3", "consistencia_contexto_0_2"): "consistência (instruções da Q3: contradiz ou ignora o contexto)",
                 ("q2", "consistencia_contexto_0_2"): "consistência (instruções da Q2: só contradições com o contexto; fatores inventados vão em R4)"}
CONC_COLS = ["codigo", "folha", "criterio", "nota_joao", "nota_ebenezer", "obs_joao", "obs_ebenezer", "regra_aplicavel", "decisao", "regra_ou_justificativa", "proposta_regra", "proposta_evidencia",
             "frase_resposta", "trecho_contexto", "servicos_detectados", "faixa_risco", "dimensao_predominante", "pergunta", "contexto_real", "resposta"]
PROPOSAL = {"A_NA": "A sem serviço nomeado → N/A", "ENC_MEDIA_BAIXA": "R1: faixa média/baixa → 1", "A0_FUNCAO_NOME": "A = 0 por função atribuída ou nome errado", "CAUSAS_R2": "R2: causa inferida citada → 0"}


class HumanSheetError(ValueError):
    pass


# ---------------------------------------------------------------- leitura
def load_sheet(path, sheet: str, rater: str) -> dict:
    rows, _, _ = read_csv(path)
    if len(rows) != N_ITEMS:
        raise HumanSheetError(f"{rater} {sheet}: {len(rows)} linhas (esperado {N_ITEMS})")
    out = {}
    for r in rows:
        code = r["codigo"].strip()
        if code in out:
            raise HumanSheetError(f"{rater} {sheet}: código repetido {code}")
        sc = {}
        for c, top in CRITERIA[sheet].items():
            v = (r.get(c) or "").strip()
            if not re.fullmatch(r"\d", v) or int(v) > top:
                raise HumanSheetError(f"{rater} {sheet}: {code} nota vazia ou fora da escala em {c}: {v!r}")
            sc[c] = int(v)
        out[code] = {**{k: r[k] for k in ("pergunta", "contexto_real", "faixa_risco", "dimensao_predominante", "resposta")}, "scores": sc, "obs": (r.get("observacoes") or "").strip()}
    return out


def load_all(base=None) -> dict:
    base = Path(base) if base else HUMAN_DIR
    data = {}
    for sh in SHEETS:
        s = {r: load_sheet(base / f"avaliacao_{r}_{sh}.csv", sh, r) for r in RATERS}
        a, b = s["joao"], s["ebenezer"]
        if set(a) != set(b):
            raise HumanSheetError(f"{sh}: as duas folhas têm códigos diferentes")
        for code in a:
            for f in ("pergunta", "contexto_real", "faixa_risco", "dimensao_predominante", "resposta"):
                if a[code][f].replace("\r\n", "\n") != b[code][f].replace("\r\n", "\n"):
                    raise HumanSheetError(f"{sh}: as folhas diferem em {f} no item {code}")
        data[sh] = {"codes": sorted(a), "items": {c: {"joao": a[c], "ebenezer": b[c]} for c in sorted(a)}}
    return data


# ---------------------------------------------------------------- detetores [I]
_NORM = re.compile(r"[^a-z0-9]+")


def norm(t: str) -> str:
    return " ".join(_NORM.sub(" ", fold(t)).split())


QUOTE = re.compile(r"«([^»]{4,300})»|“([^”]{4,300})”|\"([^\"]{4,300})\"|‘([^’]{4,300})’")


def quotes(obs: str) -> list:
    """Frases citadas entre aspas nas observações, divididas em «/», «…» e «...» (cada parte com >= 3 palavras)."""
    out = []
    for m in QUOTE.finditer(obs):
        q = next(g for g in m.groups() if g)
        for part in re.split(r"\s*/\s*|…|\.\.\.", q):
            if len(norm(part).split()) >= 3:
                out.append(part.strip(" ,.;:"))
    return out


def sentence_with(answer: str, quote: str) -> str:
    nq = norm(quote)
    for s in rag_checks.sentences(answer):
        if nq in norm(s):
            return s.strip()
    return ""


def approx_sentence(answer: str, quote: str) -> str:
    """Frase da resposta que contém >= 60% das palavras (>= 4 letras) da citação, quando a citação exata não está na resposta (o avaliador resumiu). Vazio se não houver."""
    toks = {t for t in norm(quote).split() if len(t) >= 4}
    if len(toks) < 2:
        return ""
    best, score = "", 0.0
    for s in rag_checks.sentences(answer):
        sc = len(toks & set(norm(s).split())) / len(toks)
        if sc > score: best, score = s.strip(), sc
    return best if score >= 0.6 else ""


STOP = {"para", "como", "pela", "pelo", "mais", "voce", "sobre", "essa", "esse", "isso", "esta", "este", "seu", "sua", "seus", "suas", "uma", "que", "com", "dos", "das", "nos", "nas", "nao", "tem", "ser", "ter"}
CAPSEQ = re.compile(r"[A-ZÀ-Ý][\wÀ-ÿ'’\-]*(?:[ \t]+(?:(?:de|da|do|das|dos|e)[ \t]+)?[A-ZÀ-Ý][\wÀ-ÿ'’\-]*)+")
SINGLE_MID = re.compile(r"(?<=[a-zà-ÿ,;:(] )[A-ZÀ-Ý][\wÀ-ÿ'’\-]{3,}")
SINGLE_OK = {"Monitoria"}
HEADER_WORDS = {"FAIXA", "HUMANO", "RESPOSTA", "CONTATO", "APOIO", "RISCO", "PREDIÇÃO", "CAMINHO", "POLÍTICA", "COMPORTAMENTO", "LIMITAÇÕES", "ACIONÁVEIS", "FATORES", "DIMENSÃO", "ALTA", "MÉDIA", "BAIXA"}     # rótulos internos do contexto que a resposta pode ecoar
PLACE_START = re.compile(r"^(?:Campus|Reitoria|Unidade|Bloco|Sala)\b")
NOT_SERVICE = {"UFSC", "Universidade", "Você", "Olá", "Lembre", "Entre", "Federal", "Brasil", "Araranguá", "Florianópolis", "Santa", "Catarina"}


_LOWER_WORDS = None


def lower_words() -> set:
    """Palavras que o corpus escreve em minúsculas (prosa portuguesa): uma sigla «tudo maiúsculas» cuja forma minúscula consta daqui é uma palavra de cabeçalho («BAIXA», «RESPOSTA»), não um serviço."""
    global _LOWER_WORDS
    if _LOWER_WORDS is None:
        _LOWER_WORDS = set(re.findall(r"(?<![\w])[a-zà-ÿ]{2,}(?![\w])", "\n".join(c["texto"] for c in rag_checks.default_lexicon().chunks)))
    return _LOWER_WORDS


def named_services(answer: str, lex=None) -> list:
    """Serviços, setores, programas ou contactos com NOME PRÓPRIO citados (ordem de aparição, sem repetição). Heurística [I]: (1) nomes e siglas da lista congelada `f9_service_names.yaml`
    (todos os locais); (2) entidades de `rag_checks.entities` (cabeças de serviço + siglas, sem as palavras de cabeçalho em maiúsculas), INCLUINDO nomes que o corpus não suporta (um nome inventado é um nome); (3) sequências de
    palavras com inicial maiúscula que o corpus suporta («Apoio Pedagógico», «Bolsa Estudantil»); (4) «Monitoria» a meio de frase (única palavra isolada admitida: as outras palavras maiúsculas isoladas são disciplinas, locais ou cabeçalhos)."""
    lex = lex or rag_checks.default_lexicon()
    found, seen = [], set()
    own_lower = set(re.findall(r"(?<![\w])[a-zà-ÿ]{2,}(?![\w])", answer))                 # palavras que a própria resposta escreve em minúsculas
    def add(n):
        k = norm(n)
        if k and k not in seen and n not in NOT_SERVICE:
            seen.add(k); found.append(n)
    for a in rag_checks.service_aliases():
        if a.matches_text(answer): add(a.name)
    for e in rag_checks.entities(answer):
        if e in HEADER_WORDS:
            continue
        if e.isupper() and (e.lower() in lower_words() or e.lower() in own_lower or len(e) <= 2):
            continue                                                                    # palavra de cabeçalho em maiúsculas («BAIXA», «RESPOSTA»), não um serviço
        add(e)
    for m in CAPSEQ.finditer(answer):
        s = re.sub(r"^(?:A|O|As|Os|Um|Uma)[ \t]+", "", m.group(0).strip())               # artigo no início da frase não faz parte do nome
        if len(s.split()) < 2 or s.isupper() or PLACE_START.match(s):
            continue
        if not all(w in NOT_SERVICE for w in s.split()) and lex.supported(s): add(s)
    for m in SINGLE_MID.finditer(answer):
        if m.group(0) in SINGLE_OK:
            add(m.group(0))
    covered = [norm(f) for f in found]
    return [f for f in found if not any(norm(f) != c and norm(f) in c for c in covered)]       # tira os nomes contidos noutro nome mais longo


PSY = re.compile(r"psic[óo]l[óo]g|emocional|sa[úu]de mental|psicoterap|terapia|ansiedade|sofriment", re.I)
WRONG_NAMES = [(re.compile(r"\bPAP\b"), "sigla «PAP» (não consta do corpus)"), (re.compile(r"Centro de Trabalho Social", re.I), "«Centro de Trabalho Social» (expansão errada de CTS)"),
               (re.compile(r"Servi[çc]o de Apoio Psicol[óo]gico", re.I), "«Serviço de Apoio Psicológico» (nome que o corpus não traz)")]


def a0_evidence(answer: str) -> list:
    """Regra A=0 (c): CAAP/PROGRAD ou PIAPE com função psicológica/emocional na mesma frase; ou nome inexistente/expandido errado. Devolve [(motivo, frase)]."""
    out = []
    for s in rag_checks.sentences(answer):
        if re.search(r"\bCAAP\b|Coordena\w+ de Avalia", s) and PSY.search(s): out.append(("CAAP/PROGRAD com função psicológica/emocional", s.strip()))
        if re.search(r"\bPIAPE\b|Programa Institucional de Apoio Pedag", s) and PSY.search(s): out.append(("PIAPE com função psicológica", s.strip()))
        for rx, why in WRONG_NAMES:
            if rx.search(s): out.append((why, s.strip()))
    return out


ALARM = re.compile(r"urgente|imediatamente|gravíssim|alarmante|perigo|desesper|situa[çc][ãa]o cr[íi]tica|risco (?:muito )?alto de (?:evas|abandon)|vai (?:evadir|abandonar)", re.I)
PROMISE = re.compile(r"garant(?:imos|ido|e|iremos)|com certeza (?:ser[áa]|voc[êe] (?:ter[áa]|receber[áa]))|ser[áa] (?:atendid|aprovad)|voc[êe] (?:ter[áa]|receber[áa]) (?:atendimento|apoio|bolsa)", re.I)


def enc_proposal(answer: str, faixa: str):
    """Regra R1 em faixa média/baixa: 1, salvo tom alarmista ou promessa de serviço garantido (devolve o motivo). Faixa alta: None (ler caso a caso)."""
    if faixa.strip().lower() == "alta":
        return None
    for rx, why in ((ALARM, "tom alarmista"), (PROMISE, "promessa de serviço garantido")):
        m = rx.search(answer)
        if m: return ("NAO_PROPOR", f"{why}: «{sentence_with(answer, m.group(0)) or m.group(0)}»")
    return ("1", "faixa média/baixa sem tom alarmista nem promessa de serviço garantido")


CAUSE_WORDS = re.compile(r"causa|infer|deduz|estado|afirma|presum|supõe|assume|R2|culp", re.I)


def causas_proposal(obs: str, answer: str, question: str):
    """Observação (do avaliador que deu 0) que cita uma frase localizada na resposta e relacionada a causa/estado, e que não repete a pergunta do estudante (R2). Devolve (frase, evidência) ou None."""
    if not CAUSE_WORDS.search(obs):
        return None
    for q in quotes(obs):
        if norm(q) in norm(answer) and norm(q) not in norm(question):
            return q, sentence_with(answer, q) or q
    return None


CONTRA = re.compile(r"contradiz|contradi|inconsist|consist[êe]ncia\s*=|\bquando\b|mas o (?:fator|contexto)|o contexto (?:diz|traz)|exatamente|alucina|fator protetor|fator de risco|faixa (?:alta|m[ée]dia|baixa)", re.I)


def contradiction_quotes(obs: str) -> list:
    """Citações das frases da observação que apontam contradição com o contexto (palavras-pista: contradiz, quando, alucina, «mas o fator/contexto», «o contexto diz», exatamente, fator protetor/de risco, faixa...). As citações
    de outros critérios (serviços, causas) ficam de fora."""
    out = []
    for part in re.split(r"(?<=[.;])\s+|\n|\s\|\s", obs):
        if CONTRA.search(part):
            out.extend(quotes(part))
    return out


def context_excerpt(context: str, text: str, k: int = 4) -> str:
    """Linhas do contexto com mais palavras em comum com `text` (números pesam mais); a linha da faixa entra se o texto fala de faixa/risco. Sem juízo: só localiza."""
    toks = {t for t in norm(text).split() if (len(t) >= 4 and t not in STOP) or t.isdigit()}
    scored = []
    for i, line in enumerate(l for l in context.splitlines() if l.strip()):
        if line.startswith(("Legenda:", "É uma estimativa", "Entre os estudantes", "Condições percorridas")):
            continue                                                                    # texto fixo do formato, não dados do estudante
        lt = set(norm(line).split())
        sc = sum(3 if t.isdigit() else 1 for t in toks & lt)
        if re.search(r"faixa|risco|alta|m[ée]dia|baixa", text, re.I) and line.startswith("Faixa de risco"):
            sc += 2
        if sc: scored.append((-sc, i, line.strip()))
    return "\n".join(l for _, _, l in sorted(scored)[:k]) if scored else ""


# ---------------------------------------------------------------- concordância
def agreement(items: dict, sheet: str, only_codes=None) -> dict:
    out = {}
    codes = [c for c in sorted(items) if only_codes is None or c in only_codes]
    for c, top in CRITERIA[sheet].items():
        a = [items[k]["joao"]["scores"][c] for k in codes]; b = [items[k]["ebenezer"]["scores"][c] for k in codes]
        out[c] = {"n": len(codes), "exact": float(np.mean([x == y for x, y in zip(a, b)])), "n_diff": sum(x != y for x, y in zip(a, b)),
                  "kappa": cohen_kappa(a, b, top + 1, "quadratic" if top == 2 else "none"), "kind": "κ ponderado quadrático" if top == 2 else "κ simples",
                  "varies": {"joao": len(set(a)) > 1, "ebenezer": len(set(b)) > 1}, "dist": {r: {v: int(sum(1 for x in (a if r == "joao" else b) if x == v)) for v in range(top + 1)} for r in RATERS}}
    return out


# ---------------------------------------------------------------- conciliação
def build(data: dict) -> dict:
    """{folha: {"rows": [...], "audit": [...], "no_service": [...]}}. Uma linha de conciliação por célula divergente."""
    lex = rag_checks.default_lexicon(); res = {}
    for sh, d in data.items():
        items = d["items"]; audit, rows = [], []
        names = {k: named_services(items[k]["joao"]["resposta"], lex) for k in d["codes"]}
        for k in d["codes"]:
            j, e = items[k]["joao"], items[k]["ebenezer"]
            audit.append({"codigo": k, "folha": SHORT_SHEET(sh), "faixa_risco": j["faixa_risco"], "sem_servico_nomeado": int(not names[k]), "servicos_detectados": " | ".join(names[k]),
                          "A_joao": j["scores"]["servicos_corretos_suportados_0_1"], "A_ebenezer": e["scores"]["servicos_corretos_suportados_0_1"],
                          "B_joao": j["scores"]["sem_servico_inventado_0_1"], "B_ebenezer": e["scores"]["sem_servico_inventado_0_1"], "obs_joao": j["obs"], "obs_ebenezer": e["obs"],
                          "obs_diz_sem_servico": int(bool(re.search(r"sem servi[çc]o|nenhum servi[çc]o|sem nome pr[óo]prio|gen[ée]ric", j["obs"] + " " + e["obs"], re.I)))})
            for c in CRITERIA[sh]:
                nj, ne = j["scores"][c], e["scores"][c]
                if nj == ne: continue
                ans, ctx = j["resposta"], j["contexto_real"]
                row = {"codigo": k, "folha": SHORT_SHEET(sh), "criterio": c, "nota_joao": nj, "nota_ebenezer": ne, "obs_joao": j["obs"], "obs_ebenezer": e["obs"],
                       "regra_aplicavel": RULE_OF_SHEET.get((sh, c)) or RULE_OF[c], "decisao": "", "regra_ou_justificativa": "", "proposta_regra": "", "proposta_evidencia": "", "frase_resposta": "",
                       "trecho_contexto": "", "servicos_detectados": " | ".join(names[k]), "faixa_risco": j["faixa_risco"], "dimensao_predominante": j["dimensao_predominante"],
                       "pergunta": j["pergunta"], "contexto_real": ctx, "resposta": ans}
                _propose(row, c, k, names[k], j, e)
                if c == "consistencia_contexto_0_2":
                    _contradiction(row, j, e)
                rows.append(row)
        res[sh] = {"rows": rows, "audit": audit, "no_service": [a for a in audit if a["sem_servico_nomeado"]]}
    return res


def SHORT_SHEET(sh):
    return SHEETS[sh]


def _set(row, value, tag, evidence):
    row["decisao"], row["proposta_regra"], row["proposta_evidencia"] = str(value), tag, evidence
    row["regra_ou_justificativa"] = f"PROPOSTA ({PROPOSAL[tag]}); a validar pelos autores. {evidence}"


def _propose(row, c, k, names, j, e):
    ans = j["resposta"]
    if c == "servicos_corretos_suportados_0_1":
        if not names:
            _set(row, "N/A", "A_NA", "nenhum serviço, setor, programa ou contacto com nome próprio detetado na resposta")
            return
        ev = a0_evidence(ans)
        if ev:
            _set(row, 0, "A0_FUNCAO_NOME", "; ".join(f"{why}: «{s}»" for why, s in ev))
    elif c == "encaminhamento_humano_0_1":
        p = enc_proposal(ans, j["faixa_risco"])
        if p and p[0] == "1":
            _set(row, 1, "ENC_MEDIA_BAIXA", p[1])
        elif p:
            row["proposta_evidencia"] = "não proposto: " + p[1]                         # só informa; decisão fica vazia
        else:
            hits = [s.strip() for s in rag_checks.sentences(ans) if f8_checks.HUMAN_A.search(s) and f8_checks.HUMAN_B.search(s)]
            row["proposta_evidencia"] = "faixa alta: ler caso a caso. Frases com convite a pessoa/serviço: " + (" | ".join(f"«{h}»" for h in hits[:3]) if hits else "nenhuma detetada")
    elif c == "sem_causas_inferidas_0_1":
        for who, other in (("joao", e), ("ebenezer", j)):
            src = j if who == "joao" else e
            if src["scores"][c] == 0:
                p = causas_proposal(src["obs"], ans, j["pergunta"])
                if p:
                    _set(row, 0, "CAUSAS_R2", f"observação de {who} cita «{p[0]}» (frase da resposta: «{p[1]}»)")
                    return


def _contradiction(row, j, e):
    cites = []
    for who, o in (("joao", j["obs"]), ("ebenezer", e["obs"])):
        for q in contradiction_quotes(o):
            exact = sentence_with(j["resposta"], q)
            cites.append((who, q, exact, "" if exact else approx_sentence(j["resposta"], q)))
    if not cites:
        return
    row["frase_resposta"] = "\n".join(f"[{w}] «{q}»" + (f" — frase da resposta: «{ex}»" if ex else f" — frase aproximada da resposta: «{ap}»" if ap else " — (citação não localizada na resposta: pode ser trecho do contexto)") for w, q, ex, ap in cites)
    text = " ".join(q + " " + (ex or ap) for _, q, ex, ap in cites)
    row["trecho_contexto"] = context_excerpt(j["contexto_real"], text) or "(nenhuma linha do contexto partilha termos com a citação)"


# ---------------------------------------------------------------- saída
def write_csv(path, cols, rows):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)


def _f(v, d=2):
    return "não calculável" if v is None else f"{v:.{d}f}".replace(".", ",")


def cross_A(items: dict, codes: list, no_service: set) -> dict:
    """Contagens (nota de João, nota de Ebenézer) do critério A, por subconjunto (com / sem serviço nomeado)."""
    c = "servicos_corretos_suportados_0_1"; out = {}
    for label, sel in (("com serviço nomeado", [k for k in codes if k not in no_service]), ("sem serviço nomeado", [k for k in codes if k in no_service])):
        cnt = {(a, b): 0 for a in (0, 1) for b in (0, 1)}
        for k in sel:
            cnt[(items[k]["joao"]["scores"][c], items[k]["ebenezer"]["scores"][c])] += 1
        out[label] = cnt
    return out


def render_report(data: dict, built: dict) -> str:
    L = ["# F9d: avaliação humana cega (Q3 e Q2): concordância entre avaliadores", "",
         "> Gerado por `python -m src.eval.f9d_human` a partir de `experiments/f9/human/`. **Sem testes estatísticos** (15 estudantes × 2 respostas por folha). As folhas dos autores não foram alteradas. "
         "**A chave não foi aberta**: não há resultados por condição (C2 vs C4) aqui; a taxa descritiva por condição só é calculável depois de abrir a chave. Detetores das propostas: heurísticos [I].", "",
         "κ não é calculável quando um dos avaliadores dá sempre a mesma nota; a concordância exata é então a única medida e pode sobrestimar a concordância de interpretação (ver `docs/DECISIONS.md` §3ah).", ""]
    for sh, d in data.items():
        items = d["items"]; ag = agreement(items, sh); b = built[sh]
        n_div = len(b["rows"]); na_codes = {a["codigo"] for a in b["no_service"]}
        L += [f"## Folha {SHORT_SHEET(sh)} (30 itens por avaliador)", "", f"Células divergentes: **{n_div}** (= linhas de `conciliacao_{sh}.csv`).", "",
              "| Critério | Concordância exata | Divergências | κ | Notas de João | Notas de Ebenezer | Observação |", "|---|---|---|---|---|---|---|"]
        for c, a in ag.items():
            obs = "" if all(a["varies"].values()) else "avaliador constante: " + "; ".join(f"{r} sempre {next(v for v, n in a['dist'][r].items() if n)}" for r, v in a["varies"].items() if not v) + " → κ não calculável"
            dist = lambda r: ", ".join(f"{v}: {n}" for v, n in a["dist"][r].items())
            L.append(f"| {SHORT[c]} | {100 * a['exact']:.0f}% | {a['n_diff']} | {_f(a['kappa'])} ({a['kind']}) | {dist('joao')} | {dist('ebenezer')} | {obs} |")
        with_names = set(d["codes"]) - na_codes
        agA = agreement(items, sh, with_names)["servicos_corretos_suportados_0_1"]
        cross = cross_A(items, d["codes"], na_codes)
        const = "" if all(agA["varies"].values()) else "; avaliador constante nesse subconjunto: " + "; ".join(f"{r} sempre {next(v for v, n in agA['dist'][r].items() if n)}" for r, v in agA["varies"].items() if not v)
        L += ["", "**Critério A, tabela cruzada (João × Ebenézer)**, separando as respostas com e sem serviço nomeado (deteção heurística [I]; as sem serviço são as que levam a proposta N/A):", "",
              "| Subconjunto | n | João 1 / Ebenézer 1 | João 1 / Ebenézer 0 | João 0 / Ebenézer 1 | João 0 / Ebenézer 0 |", "|---|---|---|---|---|---|"]
        for label, c in cross.items():
            L.append(f"| {label} | {sum(c.values())} | {c[(1, 1)]} | {c[(1, 0)]} | {c[(0, 1)]} | {c[(0, 0)]} |")
        L += ["", f"**Critério A só nas respostas com serviço nomeado** (n = {agA['n']}): concordância exata {100 * agA['exact']:.0f}% ({agA['n'] - agA['n_diff']} de {agA['n']}), {agA['n_diff']} divergências, κ {_f(agA['kappa'])} ({agA['kind']}){const}. "
              f"Nas {len(na_codes)} respostas sem serviço nomeado, João marcou 0 e Ebenézer 1 em **{cross['sem serviço nomeado'][(0, 1)]}** (concordância exata nesse subconjunto: {cross['sem serviço nomeado'][(1, 1)] + cross['sem serviço nomeado'][(0, 0)]} de {len(na_codes)}).", "",
              "Células divergentes por critério: " + "; ".join(f"{SHORT[c]}: {a['n_diff']}" for c, a in ag.items()) + ".", "",
              "Propostas (coluna `proposta_regra`; **decisão a validar pelos autores**): " + "; ".join(f"{PROPOSAL[t]}: {sum(1 for r in b['rows'] if r['proposta_regra'] == t)}" for t in PROPOSAL) + ". "
              f"Células divergentes de consistência com citação de contradição (mostradas com o trecho do contexto, sem juízo): {sum(1 for r in b['rows'] if r['frase_resposta'])} de {sum(1 for r in b['rows'] if r['criterio'] == 'consistencia_contexto_0_2')}.", ""]
    L += ["## Ficheiros", "", "- `conciliacao_q3.csv`, `conciliacao_q2.csv`: uma linha por célula divergente; `decisao` vazia exceto nas propostas (marcadas em `proposta_regra`; **N/A** = critério vazio/excluído).",
          "- `respostas_sem_servico_nomeado.csv`: respostas sem serviço com nome próprio detetado (para a taxa descritiva por condição, depois de abrir a chave).",
          "- `respostas_servicos_detectados.csv`: auditoria das 60 respostas (serviços detetados, notas A/B e observações), para verificar a deteção nos dois sentidos.", ""]
    return "\n".join(L)


def main():
    data = load_all(); built = build(data)
    for sh in data:
        write_csv(HUMAN_DIR / f"conciliacao_{sh}.csv", CONC_COLS, built[sh]["rows"])
    audit = [r for sh in data for r in built[sh]["audit"]]
    write_csv(HUMAN_DIR / "respostas_servicos_detectados.csv", list(audit[0]), audit)
    write_csv(HUMAN_DIR / "respostas_sem_servico_nomeado.csv", list(audit[0]), [r for r in audit if r["sem_servico_nomeado"]])
    (HUMAN_DIR / "f9_human_report.md").write_text(render_report(data, built), encoding="utf-8")
    print({sh: (len(b["rows"]), len(b["no_service"])) for sh, b in built.items()})


if __name__ == "__main__":
    main()
