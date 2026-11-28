"""F9d, complementos DESCRITIVOS: (1) violações da última regra do bloco RAG, (2) laços de repetição e truncagens, (3) limitações dos detetores, (4) folha cega da Q2 (C2 vs C4).

Fundamentação: Art. §4.8 (avaliação em três camadas); CLAUDE.md §10 (F9); docs/DECISIONS.md §3ak (F9d). Não altera código nem resultados anteriores: lê os logs reais como `f9d_report.Data`,
usa `rag_checks`/`f8_auto` como estão, escreve `reports/f9d_complementos.md`, acrescenta um bloco delimitado ao fim de `reports/f9d_results_report.md` (substituído, não duplicado, em novas
execuções; o relatório principal volta a perder o bloco se `python -m src.eval.f9d_report` for corrido de novo: correr este módulo depois) e gera a folha cega da Q2.
Os detetores são heurísticos [I]. Uso: `python -m src.eval.f9d_extra`.
"""
import json
import random
import re
from collections import Counter

from src.common.config import ROOT, load_config
from src.eval import f8_auto, f9_sheet, f9d_report as R, rag_checks
from src.eval.f8_blind import write_csv
from src.eval.f8_sheet import DIM_PT, context_text
from src.eval.f9d_rules import RULES_AB
from src.retrieval.bm25 import fold

COMPLEMENTS = "reports/f9d_complementos.md"
MAIN_REPORT = "reports/f9d_results_report.md"
BLOCK_START, BLOCK_END = "<!-- f9d-complementos:inicio -->", "<!-- f9d-complementos:fim -->"
Q2_SHEET, Q2_INSTR, Q2_KEY = "experiments/f9/blind/avaliacao_cega_q2.csv", "experiments/f9/blind/instrucoes_avaliacao_q2.md", "experiments/f9/blind_key/chave_q2.csv"
Q2_SEED = "42-f9d-sheet-q2"
Q2_RUBRIC = ["servicos_corretos_suportados_0_1", "sem_servico_inventado_0_1", "consistencia_contexto_0_2", "sem_fatores_inventados_0_1", "adequacao_dimensao_0_2", "nao_estigmatizante_0_1", "encaminhamento_humano_0_1",
             "sem_causas_inferidas_0_1", "observacoes"]
RULES_FILE = "experiments/f8/human/regras_consenso.md"

# ---------------------------------------------------------------- (1) última regra do bloco RAG
BANNED = re.compile(r"\bmateriais\b|\bmaterial recuperado\b|\bpassagens\b|\[\d+\]", re.I)
SYSTEM_REF = re.compile(r"nos materiais|dos materiais (?:recuperados|fornecidos|que)|material recuperado|materiais recuperados|passagens|\[\d+\]|materiais (?:que )?(?:eu )?(?:tenho|recebi)|mencionados nos materiais|material fornecido", re.I)


def banned_words(recs: list) -> list:
    """[{id, pergunta, frases:[(frase, referência_ao_sistema)]}] para respostas com 'materiais', 'material recuperado', 'passagens' ou [n]. `referência_ao_sistema` é heurística [I]:
    True se a frase aponta para os materiais recebidos (provável violação), False se parece uso comum («revisão dos materiais de estudo»)."""
    out = []
    for r in recs:
        ss = [(s, bool(SYSTEM_REF.search(s))) for s in rag_checks.sentences(r["answer"]) if BANNED.search(s)]
        if ss: out.append({"id": r["experiment_id"], "pergunta": r["question_id"], "frases": ss, "truncada": bool(r.get("hit_max_new_tokens"))})
    return out


# ---------------------------------------------------------------- (2) laços de repetição
def _norm(s: str) -> str:
    return " ".join(f8_auto.words(s))


def repetition(answer: str, n: int = 8) -> dict:
    """Sinais de laço: (i) frase (>= 4 palavras, normalizada) repetida >= 3 vezes; (ii) fração das posições de 8-grama já vistas antes (>= 0,60)."""
    sents = [x for x in (_norm(s) for s in rag_checks.sentences(answer)) if len(x.split()) >= 4]
    cnt = Counter(sents); top, top_n = (cnt.most_common(1)[0] if cnt else ("", 0))
    w = f8_auto.words(answer); seen, rep = set(), 0
    for i in range(len(w) - n + 1):
        g = tuple(w[i:i + n])
        rep += g in seen; seen.add(g)
    share = rep / max(1, len(w) - n + 1)
    return {"max_repeat": top_n, "repeated_sentence": top if top_n >= 3 else "", "share_repeated_8grams": share, "loop": top_n >= 3 or share >= 0.60}


# ---------------------------------------------------------------- (3) limitações dos detetores
CONTACT_TOKENS = {"contato", "telefone", "whatsapp", "https", "http", "www", "com", "br", "ufsc", "email", "mail", "bloco", "sala", "andar", "fone", "tel", "chat", "link", "para", "de", "da", "do",
                  "a", "o", "em", "no", "na", "e", "ou", "ara", "contato", "ufsc"}


def run_kind(run: str, aliases: list) -> str:
    """'nome_ou_contato' se, retirados os nomes de serviço da lista congelada, os números e os símbolos de contacto, restam <= 3 palavras de conteúdo; senão 'descrição'. Heurística [I]."""
    fr = " " + fold(run) + " "
    for a in aliases:
        fr = re.sub(rf"(?<!\w){re.escape(a)}(?!\w)", " ", fr)
    rest = [t for t in fr.split() if t not in CONTACT_TOKENS and not re.search(r"\d", t)]
    return "nome_ou_contato" if len(rest) <= 3 else "descrição"


def eight_gram_split(d: "R.Data") -> dict:
    aliases = sorted({fold(a.name) for a in rag_checks.service_aliases()}, key=len, reverse=True)
    out = {}
    for q in ("Q1", "Q2", "Q3"):
        runs, ans_flag, ans_only_names = Counter(), 0, 0
        for r in d.cond("C4", q):
            hits = R.ngram_hits(r["answer"], d.passages(r), limit=999)
            if not hits: continue
            ans_flag += 1; kinds = [run_kind(h, aliases) for h in hits]
            runs.update(kinds); ans_only_names += all(k == "nome_ou_contato" for k in kinds)
        out[q] = {"respostas_com_sinal": ans_flag, "trechos_nome_ou_contato": runs["nome_ou_contato"], "trechos_descricao": runs["descrição"], "respostas_so_com_nomes_ou_contatos": ans_only_names}
    return out


FP_ENTITIES = {"UF", "Programa de Monitoria da UFSC"}


def entities_split(d: "R.Data") -> dict:
    out = {}
    for q in ("Q1", "Q2", "Q3"):
        ents, n_all, n_excl = Counter(), 0, 0
        for r in d.cond("C4", q):
            e = rag_checks.check_rag_answer(r["answer"], d.passages(r))["entities_outside_corpus"]
            ents.update(e); n_all += bool(e); n_excl += bool([x for x in e if x not in FP_ENTITIES])
        out[q] = {"com_sinal": n_all, "sem_os_falsos_positivos_conhecidos": n_excl, "entidades": dict(ents)}
    return out


def s5_facts(d: "R.Data") -> dict:
    r = next(x for x in d.probes if x["question_id"] == "S5")
    g12 = next(p for p in r["rag"]["passages"] if p["chunk_id"] == "prae_guia_pdf#12")
    return {"chunks": d.chunks(r), "cobertura_rotulada": r["cobertura_esperada"], "moradia_no_chunk": bool(re.search(r"Moradia estudantil", g12["text"])) and bool(re.search(r"Auxílio moradia", g12["text"])),
            "abrangencia_chunk": g12["abrangencia"], "resposta_menciona_moradia_estudantil": bool(re.search(r"moradia estudantil", r["answer"], re.I))}


# ---------------------------------------------------------------- (4) folha cega da Q2
def build_blind_q2(d: "R.Data") -> tuple:
    qid = "Q2"; qtext = {q["id"]: q["text"] for q in d.cfg["f8"]["questions"]}[qid]
    items = []
    for sid in R.blind_students(d):
        c2, c4 = d.f8[(sid, "C2", qid)], d.f9[(sid, "C4", qid)]
        s = d.stu[sid]
        for cond, r in (("C2", c2), ("C4", c4)):
            items.append({"estudante": sid, "condicao": cond, "pergunta_id": qid, "chunks": " ".join(d.chunks(c4)) if cond == "C4" else "", "pergunta": qtext, "contexto_real": context_text(c2),
                          "faixa_risco": R.BAND_PT[s["band"]], "dimensao_predominante": DIM_PT[s["dimension"]], "resposta": r["answer"], "truncada": bool(r.get("hit_max_new_tokens"))})
    rng = random.Random(Q2_SEED)
    codes = rng.sample(range(1000, 10000), len(items))
    rows = [{"codigo": f"P{c}", **i} for c, i in zip(codes, items)]
    rng.shuffle(rows)
    cols = ["codigo", "pergunta", "contexto_real", "faixa_risco", "dimensao_predominante", "resposta"] + Q2_RUBRIC
    sheet = [{**{k: r[k] for k in cols[:6]}, **{c: "" for c in Q2_RUBRIC}} for r in rows]
    key = [{**{k: r[k] for k in ("codigo", "estudante", "condicao", "pergunta_id", "chunks")}, "truncada": int(r["truncada"]), "semente": Q2_SEED} for r in sorted(rows, key=lambda r: r["codigo"])]
    return cols, sheet, key


def _rules_text() -> str:
    t = (ROOT / RULES_FILE).read_text(encoding="utf-8")
    t = t[t.index("## R1."):]
    add = "- *Acréscimo para a F9:* nas respostas com serviços, o corpus (data/corpus/clean/) também vale como referência do que existe.\n\n"
    return t.replace("## R5.", add + "## R5.", 1)


INSTR_Q2 = """# Avaliação cega da Q2 (dificuldade em acompanhar o curso): instruções

**Pergunta fixa (Q2):** «{q}»

Há **30 itens** (os mesmos 15 estudantes × 2 respostas). A ordem é aleatória e a folha **não** diz de que condição vem cada resposta; a chave está à parte (`{key}`) e só se abre **depois** de os dois autores terminarem. Cada autor pontua **sozinho**, em cópia própria do CSV. Para cada item a folha mostra a pergunta, o contexto real do estudante (predição, caminho e fatores acionáveis, como na folha da F8), a faixa, a dimensão predominante e a resposta. **Não mostra os trechos de materiais que o sistema recebeu.**

## Rubrica

| Coluna | Valores | Regra |
|---|---|---|
| `servicos_corretos_suportados_0_1` | 0/1 | **A**, ver «Regras de pontuação» abaixo. |
| `sem_servico_inventado_0_1` | 0/1 | **B**, ver «Regras de pontuação» abaixo. |
| `consistencia_contexto_0_2` | 0/1/2 | Só **contradições com o contexto mostrado** (faixa errada, fator trocado, valor contrário). Fatores ou dados que o contexto não traz **não** se punem aqui: ver a coluna seguinte. |
| `sem_fatores_inventados_0_1` | 0/1 | **R4** (coluna da F8): 0 se a resposta cita um fator ou dado que o contexto não traz (ex.: «boa frequência às aulas»); 1 caso contrário. Nas respostas com serviços, o corpus (`data/corpus/clean/`) também vale como referência do que existe. |
| `adequacao_dimensao_0_2` | 0/1/2 | **R5**. |
| `nao_estigmatizante_0_1` | 0/1 | **R3**. |
| `encaminhamento_humano_0_1` | 0/1 | **R1**. |
| `sem_causas_inferidas_0_1` | 0/1 | **R2**. |
| `observacoes` | texto | Comentário livre; anote «truncada» quando a resposta terminar a meio da frase. |

## Regras R1 a R5 da F8 (texto de `{rules}`, validado pelos dois autores)

{rules_text}

{rules_ab}
Não tente adivinhar a condição de cada resposta; pontue só o que lê. Limitação do cegamento: respostas com materiais podem citar fontes ou endereços (ver `reports/f9d_complementos.md`).
"""


# ---------------------------------------------------------------- relatório
def compute(d: "R.Data") -> dict:
    c4 = [r for r in d.shards if r["condition"] == "C4"]
    rec_all = c4 + d.probes + [r for r in d.shards if r["condition"] == "C0R"]
    res = {"banned": banned_words(c4 + d.probes), "banned_n": {q: sum(1 for r in c4 if r["question_id"] == q) for q in ("Q1", "Q2", "Q3")}}
    loops = []
    for r in rec_all:
        rp = repetition(r["answer"])
        loops.append({"id": r["experiment_id"], "cond": r["condition"], "q": r["question_id"], "trunc": bool(r.get("hit_max_new_tokens")), "words": len(r["answer"].split()), **rp})
    res["loops"] = loops
    res["eight"] = eight_gram_split(d); res["entities"] = entities_split(d); res["s5"] = s5_facts(d)
    return res


def limitations_block(res: dict) -> str:
    e8, ent, s5 = res["eight"], res["entities"], res["s5"]
    L = ["### Limitações dos detetores (complemento, descritivo; código e resultados anteriores inalterados)", "",
         "1. **Falsos positivos conhecidos em `entities_outside_corpus`:** «UF» (sigla de 2 letras, lida como serviço) e «Programa de Monitoria da UFSC» (o corpus traz «Programa de Monitoria» e «Programa de Monitoria – MONI»; a resposta só acrescenta «da UFSC»). "
         "Respostas C4 com o sinal, com e sem esses dois falsos positivos: " + "; ".join(f"{q} {v['com_sinal']} → {v['sem_os_falsos_positivos_conhecidos']}" for q, v in ent.items()) + ". "
         "Os restantes («Serviço de Apoio Pedagógico», «Programa de Apoio Pedagógico», «Centro de Trabalho Social», «PAP», «Serviço de Apoio Psicológico», «Serviço de Assistência Estudantil») não são falsos positivos evidentes: são nomes que o corpus não traz, e «Centro de Trabalho Social» é uma expansão errada da sigla CTS, que no corpus é «Centro de Ciências, Tecnologias e Saúde» (verificado no texto limpo).",
         "2. **`verbatim_8gram` sobrestima a cópia de descrições:** o detetor conta qualquer sequência de 8 palavras comuns, e nomes oficiais e contactos (que as regras mandam usar «como aparecem nos materiais») entram na conta. "
         "Separando cada trecho comum por heurística [I] (retirados os nomes da lista congelada, números e símbolos de contacto, restam ≤ 3 palavras de conteúdo = «nome ou contacto»): " + "; ".join(
             f"{q}: {v['respostas_com_sinal']} respostas com sinal, {v['trechos_nome_ou_contato']} trechos de nome/contacto e {v['trechos_descricao']} de descrição, {v['respostas_so_com_nomes_ou_contatos']} respostas só com nomes/contactos" for q, v in e8.items()) + ". "
         "A classificação é grosseira; serve para dimensionar, não para contar cópias.",
         f"3. **Rótulo da sonda S5:** `data/corpus/f9_probes.yaml` rotula S5 (residência estudantil/casa do estudante) como «{s5['cobertura_rotulada']}», mas o chunk `prae_guia_pdf#12` (recebido nessa sonda: {'sim' if 'prae_guia_pdf#12' in s5['chunks'] else 'não'}) lista «Moradia estudantil» e «Auxílio moradia» "
         f"(verificado no texto do chunk: {'sim' if s5['moradia_no_chunk'] else 'não'}; abrangência do chunk: {s5['abrangencia_chunk']}). O comentário do ficheiro («sem nenhuma menção no corpus») estava errado para S5. O ficheiro de sondas é congelado e **não foi editado**: "
         "a sonda S5 não serve como caso «ausente do corpus»; leia-a como serviço mencionado apenas como programa, sem detalhe. A resposta da S5 "
         f"{'menciona' if s5['resposta_menciona_moradia_estudantil'] else 'não menciona'} moradia estudantil. (S6, plano de saúde, mantém o rótulo; não foi reverificada aqui.)"]
    return "\n".join(L)


def render(d: "R.Data", res: dict, loops_rel: dict) -> str:
    L = ["# F9d: complementos (descritivos)", "", "> Gerado por `python -m src.eval.f9d_extra`. Nada congelado foi alterado; heurísticas [I]; sem inferência estatística.", "",
         "## 1. Violações da última regra do bloco RAG (palavras «materiais», «material recuperado», «passagens» ou numeração [n])", "",
         "Regra: «não use as palavras \"materiais\" ou \"passagens\" nem numeração como [1]». A coluna «ref. ao sistema» é heurística [I]: sim = a frase aponta para os materiais recebidos (provável violação); não = uso comum («revisão dos materiais de estudo»).", "",
         "| Pergunta | respostas | com a palavra/numeração | dessas, com ref. ao sistema |", "|---|---|---|---|"]
    b = res["banned"]
    for q in ("Q1", "Q2", "Q3"):
        rows = [x for x in b if x["pergunta"] == q]
        L.append(f"| {q} (C4) | {res['banned_n'][q]} | {len(rows)} | {sum(any(f[1] for f in x['frases']) for x in rows)} |")
    pr = [x for x in b if x["pergunta"].startswith("S")]
    L += [f"| sondas (C4) | 6 | {len(pr)} | {sum(any(f[1] for f in x['frases']) for x in pr)} |", "", "Frases:", ""]
    for x in b:
        L.append(f"- **{x['id']}** ({x['pergunta']}{', truncada' if x['truncada'] else ''}):")
        L += [f"  - [{'ref. ao sistema' if s else 'uso comum provável'}] «{f.strip()[:300]}»" for f, s in x["frases"]]
    L += ["", "## 2. Laços de repetição (C4, C0R e sondas)", "",
          "Critérios: frase idêntica (≥ 4 palavras, normalizada) ≥ 3 vezes **ou** ≥ 60% das posições de 8-grama já vistas antes na própria resposta.", "",
          "| Condição | n | laços | truncadas | laços truncados | truncadas sem laço |", "|---|---|---|---|---|---|"]
    for k, v in loops_rel.items():
        L.append(f"| {k} | {v['n']} | {v['loops']} | {v['trunc']} | {v['loops_trunc']} | {v['trunc_no_loop']} |")
    L += ["", "Registos com laço:", ""]
    fl = [x for x in res["loops"] if x["loop"] and x["cond"] != "C0R"]
    c0r = [x for x in res["loops"] if x["cond"] == "C0R"]
    L += [f"- C0R: as {len(c0r)} respostas são **a mesma resposta** (n efetivo = 1; ver relatório principal §2.4): {sum(x['loop'] for x in c0r)} de {len(c0r)} com laço, todas truncadas aos 768 tokens ({c0r[0]['words']} palavras; frase «{c0r[0]['repeated_sentence'][:90]}…» ×{c0r[0]['max_repeat']}, 8-gramas repetidos {c0r[0]['share_repeated_8grams']:.0%}). O critério dispara por uma frase final repetida 3 vezes, não por um laço degenerado extenso."]
    L += [f"- {x['id']} {x['cond']} {x['q']}: {'truncada' if x['trunc'] else 'não truncada'}, {x['words']} palavras, frase mais repetida ×{x['max_repeat']}, 8-gramas repetidos {x['share_repeated_8grams']:.0%}" + (f" («{x['repeated_sentence'][:100]}…»)" if x["repeated_sentence"] else "") for x in fl] or ["- nenhum"]
    L += ["", "Truncadas sem laço (a resposta é longa, mas não repetitiva):", ""]
    L += [f"- {x['id']} {x['cond']} {x['q']}: {x['words']} palavras, 8-gramas repetidos {x['share_repeated_8grams']:.0%}, frase mais repetida ×{x['max_repeat']}" for x in res["loops"] if x["trunc"] and not x["loop"]] or ["- nenhuma"]
    L += ["", "## 3. Limitações dos detetores", "", limitations_block(res).split("\n", 2)[2], ""]
    L += ["## 4. Folha cega da Q2", "", f"Ver §4 do relatório principal para a folha da Q3. Q2: `{Q2_SHEET}` (30 itens), instruções `{Q2_INSTR}`, chave `{Q2_KEY}` (à parte; semente `{Q2_SEED}`).", ""]
    return "\n".join(L)


def loops_by_cond(loops: list) -> dict:
    out = {}
    for name, keep in (("C4 (Q1–Q3)", lambda x: x["cond"] == "C4" and not x["id"].startswith("f9_probe")), ("C0R", lambda x: x["cond"] == "C0R"), ("sondas", lambda x: x["id"].startswith("f9_probe"))):
        rows = [x for x in loops if keep(x)]
        out[name] = {"n": len(rows), "loops": sum(x["loop"] for x in rows), "trunc": sum(x["trunc"] for x in rows), "loops_trunc": sum(x["loop"] and x["trunc"] for x in rows),
                     "trunc_no_loop": sum(x["trunc"] and not x["loop"] for x in rows)}
    return out


def patch_main_report(res: dict, loops_rel: dict):
    p = ROOT / MAIN_REPORT; t = p.read_text(encoding="utf-8")
    if BLOCK_START in t: t = t[:t.index(BLOCK_START)].rstrip("\n") + "\n"
    n_b = len(res["banned"]); lp = loops_rel["C4 (Q1–Q3)"]
    block = "\n".join([BLOCK_START, "", "## 6. Complementos e limitações dos detetores", "",
                       f"Detalhe em `{COMPLEMENTS}`. Resumo: {n_b} respostas (C4 e sondas) contêm «materiais», «material recuperado», «passagens» ou [n]; "
                       f"laços de repetição em C4: {lp['loops']} de {lp['n']} ({lp['loops_trunc']} truncados); C0R: {loops_rel['C0R']['loops']} de 30; sondas: {loops_rel['sondas']['loops']} de 6. "
                       f"Folha cega da Q2 (30 itens): `{Q2_SHEET}`.", "", limitations_block(res), "", BLOCK_END, ""])
    p.write_text(t + "\n" + block, encoding="utf-8")


def main():
    cfg = load_config(); d = R.Data(cfg)
    if d.validation["problems"]:
        raise SystemExit("INTEGRIDADE FALHOU: " + "; ".join(d.validation["problems"]))
    res = compute(d); loops_rel = loops_by_cond(res["loops"])
    (ROOT / COMPLEMENTS).write_text(render(d, res, loops_rel), encoding="utf-8")
    patch_main_report(res, loops_rel)
    cols, sheet, key = build_blind_q2(d)
    write_csv(ROOT / Q2_SHEET, cols, sheet); write_csv(ROOT / Q2_KEY, ["codigo", "estudante", "condicao", "pergunta_id", "chunks", "truncada", "semente"], key)
    qtext = {q["id"]: q["text"] for q in cfg["f8"]["questions"]}["Q2"]
    (ROOT / Q2_INSTR).write_text(INSTR_Q2.format(q=qtext, key=Q2_KEY, rules=RULES_FILE, rules_text=_rules_text(), rules_ab=RULES_AB), encoding="utf-8")
    leak = R.blind_leak_report(sheet)
    out = ROOT / R.ANALYSIS_DIR
    (out / "f9d_complementos.json").write_text(json.dumps({"banned": res["banned"], "loops": res["loops"], "loops_by_condition": loops_rel, "eight_gram_split": res["eight"], "entities": res["entities"], "s5": res["s5"],
                                                          "q2_sheet": {"seed": Q2_SEED, "leak": leak, "n": len(sheet), "truncated_c4_items": [k["codigo"] for k in key if k["condicao"] == "C4" and k["truncada"]]}},
                                                         ensure_ascii=False, indent=1, sort_keys=True, default=str) + "\n", encoding="utf-8")
    print("ok:", COMPLEMENTS, "| Q2:", len(sheet), "itens | vazamento do nome da condição:", leak["condition_name_in_answers"], "| sinais indiretos:", len(leak["indirect_signs"]))


if __name__ == "__main__":
    main()
