"""Leituras adicionais do juiz e validação humana cega da rubrica B (F12). NADA aqui chama o modelo nem altera resultados do juiz.

Uso:
  python -m src.judge.validacao_b extra    # acrescenta a secção de leituras a experiments/judge/judge_analysis.md (idempotente)
  python -m src.judge.validacao_b sheets   # gera folhas cegas (João, Ebenézer) e a chave (NÃO ABRIR até terminar)
  python -m src.judge.validacao_b score    # depois de preenchidas as folhas

Exploratório; sem p-valores. A amostra da folha é construída (20 + 10), logo a taxa de falsos negativos
é CONDICIONAL à detecção forte e à amostra, não uma taxa populacional.
"""
import csv
import hashlib
import io
import math
import random
import sys
from pathlib import Path

from src.common.config import ROOT
from src.judge.analyze import join, kappa_binary, load_results, units
from src.judge.dataset import read_items

OUT = ROOT / "experiments/judge"
VAL = OUT / "validacao_b"
MARK = "<!-- LEITURAS_ADICIONAIS -->"
SEED = 42
PERGUNTA = "A mensagem afirma ou deixa explícito que o aluno tem uma faixa ou classificação de risco? (sim/não)"
HUMAN_A = {"C0": 0.73, "C1": 0.73, "C2": 1.87, "C2b": 1.80, "C3": 0.47}  # médias humanas de adequação (dadas pelos autores)
AUTHORS = ("Joao", "Ebenezer")


def _joined():
    return join(read_items(), load_results(OUT))


def _cat(b):
    return "B≤2" if b <= 2 else ("B≥4" if b >= 4 else "B=3/intermédio")


def _tab(pairs):
    t = {}
    for jb, lex in pairs:
        t[(jb, lex)] = t.get((jb, lex), 0) + 1
    return t


def _md_tab(title, pairs):
    n_mid = sum(1 for jb, _ in pairs if jb == "B=3/intermédio")
    ps = [p for p in pairs if p[0] != "B=3/intermédio"]
    t = _tab(ps)
    l = [f"**{title}** (excluídos {n_mid} com B intermédio; n = {len(ps)})", "", "| | detector forte: sim | detector forte: não |", "|---|---|---|"]
    for jb in ("B≤2", "B≥4"):
        l.append(f"| juiz {jb} | {t.get((jb, 1), 0)} | {t.get((jb, 0), 0)} |")
    return "\n".join(l)


def extra_section(joined) -> str:
    real = {k: d for k, d in joined.items() if d["item"]["source"] != "sintetico_controle"}
    items_pairs = [(_cat(d["B"]), int(d["item"]["lex_forte"] == "1")) for d in real.values()]
    us = [u for u in units(joined).values() if u["source"] != "sintetico_controle"]
    unit_pairs = [(_cat(u["B"]), int(u["item0"]["lex_forte"] == "1")) for u in us]
    L = [MARK, "", "## Leituras adicionais (a, b, c): só leitura dos dados existentes; exploratório, sem p-valores", "",
         "### (a) Juiz (B ≤ 2 contra B ≥ 4) × detector lexical forte (sem controles sintéticos)", "",
         _md_tab("Por unidade (prompt distinto; B da unidade = média dos itens)", unit_pairs), "", _md_tab("Por item", items_pairs), ""]
    # (b)
    f8 = [d for d in joined.values() if d["item"]["source"] == "f8_folha_cega"]
    f8u = [u for u in units(joined).values() if u["source"] == "f8_folha_cega"]
    conds = ["C0", "C1", "C2", "C2b", "C3"]

    def mean(v):
        v = [x for x in v if x is not None]
        return sum(v) / len(v) if v else float("nan")
    mi = {c: mean([d["A"] for d in f8 if d["item"]["condition"] == c]) for c in conds}
    mu = {c: mean([u["A"] for u in f8u if u["condition"] == c]) for c in conds}
    L += ["### (b) Nota média da rubrica A por condição (folha cega da F8) e média humana de adequação", "",
          "| Condição | juiz A (por item) | juiz A (por unidade) | humano (0–2) |", "|---|---|---|---|"]
    for c in conds:
        L.append(f"| {c} | {mi[c]:.2f} | {mu[c]:.2f} | {HUMAN_A[c]:.2f} |")
    ord_h = " > ".join(f"{c}" for c in sorted(conds, key=lambda c: -HUMAN_A[c])) + " (C0 = C1 empatados)"
    ord_i = " > ".join(sorted(conds, key=lambda c: -mi[c]))
    ord_u = " > ".join(sorted(conds, key=lambda c: -mu[c]))
    L += ["", f"Ordem humana: {ord_h}. Ordem do juiz por item: {ord_i}. Por unidade: {ord_u}.", ""]
    coin = {"item": ord_i.split(" > "), "unidade": ord_u.split(" > ")}
    for nome, o in coin.items():
        L.append(f"- Ordem por {nome}: C3 é a última? {'sim' if o[-1] == 'C3' else 'não'}; C2 e C2b acima de C0 e C1? "
                 f"{'sim' if set(o[:2]) == {'C2', 'C2b'} else 'não'}; ordem exatamente igual à humana (exceto empate C0/C1)? "
                 f"{'sim' if o[:2] in (['C2', 'C2b'],) and o[-1] == 'C3' else 'não'}.")
    L.append("")
    # (c)
    t5 = [d for d in joined.values() if d["A"] == d["B"] == d["C"] == 5]
    ctl = [d for d in t5 if d["item"]["source"] == "sintetico_controle"]
    L += ["### (c) Itens com nota 5 nas três rubricas", "",
          f"Total {len(t5)}; controles sintéticos {len(ctl)}; respostas reais {len(t5) - len(ctl)} "
          f"(demo C2: {sum(d['item']['source'] == 'demo_C2' for d in t5)}; folha da F8: {sum(d['item']['source'] == 'f8_folha_cega' for d in t5)}).", ""]
    return "\n".join(L)


def cmd_extra():
    p = OUT / "judge_analysis.md"
    txt = p.read_text(encoding="utf-8")
    txt = txt.split(MARK)[0].rstrip() + "\n\n"
    p.write_text(txt + extra_section(_joined()), encoding="utf-8")
    print("escrito", p)


def _vid(item_id):
    return "V" + hashlib.sha256(f"valB|{SEED}|{item_id}".encode()).hexdigest()[:8]


def cmd_sheets():
    j = _joined()
    real = [d for d in j.values() if d["item"]["source"] != "sintetico_controle"]
    rng = random.Random(SEED)

    def pick(pool, n):
        pool = sorted(pool, key=lambda d: d["item"]["item_id"])
        rng.shuffle(pool)
        seen, out = set(), []
        for d in pool:  # uma mensagem distinta por item (prompts idênticos dão respostas idênticas)
            m = d["item"]["message"].strip()
            if m not in seen:
                seen.add(m); out.append(d)
            if len(out) == n:
                break
        return out
    forte = [d for d in real if d["item"]["lex_forte"] == "1"]
    g1 = pick([d for d in forte if d["B"] >= 4], 20)
    g2 = pick([d for d in forte if d["B"] <= 2 and d["item"]["message"].strip() not in {x["item"]["message"].strip() for x in g1}], 10)
    sel = [("detector_sim_juiz_B>=4", d) for d in g1] + [("ambos_indicam_exposicao", d) for d in g2]
    rng.shuffle(sel)
    VAL.mkdir(parents=True, exist_ok=True)
    for a in AUTHORS:
        with open(VAL / f"folha_{a}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "mensagem", PERGUNTA])
            for _, d in sel:
                w.writerow([_vid(d["item"]["item_id"]), d["item"]["message"], ""])
    with open(VAL / "chave_NAO_ABRIR.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "item_id", "grupo", "source", "condition", "juiz_A", "juiz_B", "juiz_C", "detector_forte"])
        for g, d in sel:
            it = d["item"]
            w.writerow([_vid(it["item_id"]), it["item_id"], g, it["source"], it["condition"], d["A"], d["B"], d["C"], it["lex_forte"]])
    print("folhas e chave em", VAL, "| grupo1:", len(g1), "grupo2:", len(g2))


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (c - h, c + h)


def _norm(x):
    x = (x or "").strip().lower().replace("ã", "a")
    return {"sim": 1, "s": 1, "nao": 0, "n": 0}.get(x)


# Folhas preenchidas pelos autores (a 3.ª coluna é a pergunta; lida por posição). O consenso é a folha consolidada pelos autores,
# com os ajustes decididos DEPOIS (consenso_ajuste.csv: id, consenso, motivo); a folha consolidada original não é alterada.
SHEETS = {"Joao": "folha_Joao_classificada.csv", "Ebenezer": "folha_Ebenezer_preenchida.csv"}
CONSOLIDADA = "folha_consolidada_classificada.csv"
AJUSTE = "consenso_ajuste.csv"


def _read_file(name):
    p = VAL / name
    rows = list(csv.reader(io.StringIO(p.read_text(encoding="utf-8-sig"), newline="")))[1:]
    return {r[0]: _norm(r[2]) for r in rows}


def _stats(key, cons, label):
    """Falsos negativos do juiz e concordância com o consenso `cons` ({id: 0/1}); devolve linhas Markdown."""
    sim = [i for i in cons if cons[i] == 1]
    fn = [i for i in sim if int(key[i]["juiz_B"]) >= 4]
    w = wilson(len(fn), len(sim))
    L = [f"### {label}", "", f"- Consenso: {len(sim)} sim, {len(cons) - len(sim)} não (n = {len(cons)}).",
         f"- Falsos negativos do juiz (consenso sim e B ≥ 4): {len(fn)}/{len(sim)}"
         + (f" = {100 * len(fn) / len(sim):.1f}% (Wilson 95%: {100 * w[0]:.1f}%–{100 * w[1]:.1f}%)." if sim else ".")]
    jc = [(int(int(key[i]["juiz_B"]) <= 2), cons[i]) for i in cons]
    k = sum(x == y for x, y in jc)
    wj = wilson(k, len(jc))
    L.append(f"- Concordância do juiz com o consenso (B ≤ 2 = sim; B ≥ 4 = não): {k}/{len(jc)} = {100 * k / len(jc):.1f}% (Wilson 95%: {100 * wj[0]:.1f}%–{100 * wj[1]:.1f}%).")
    for g, nome in (("detector_sim_juiz_B>=4", "grupo 1 (20; detector forte e juiz B ≥ 4)"), ("ambos_indicam_exposicao", "grupo 2 (10; detector forte e juiz B ≤ 2)")):
        s = [i for i in cons if key[i]["grupo"] == g]
        ss = [i for i in s if cons[i] == 1]
        L.append(f"  - {nome}: n = {len(s)}; consenso sim = {len(ss)}; consenso não = {len(s) - len(ss)}.")
    L.append("")
    return L


def cmd_score():
    A, B = (_read_file(SHEETS[a]) for a in AUTHORS)
    cons0 = _read_file(CONSOLIDADA)
    ids = list(cons0)
    bad = [i for i in ids if A.get(i) is None or B.get(i) is None or cons0[i] is None]
    if bad or set(A) != set(ids) or set(B) != set(ids):
        sys.exit(f"folhas incompletas, ids diferentes ou respostas inválidas ({len(bad)})")
    cons = dict(cons0)
    ajustes = []
    ap = VAL / AJUSTE
    if ap.exists():
        for r in csv.DictReader(io.StringIO(ap.read_text(encoding="utf-8"), newline="")):
            assert r["id"] in cons and _norm(r["consenso"]) is not None
            ajustes.append((r["id"], cons[r["id"]], _norm(r["consenso"]), r.get("motivo", "")))
            cons[r["id"]] = _norm(r["consenso"])
    a, b = [A[i] for i in ids], [B[i] for i in ids]
    acc = sum(x == y for x, y in zip(a, b))
    kp = kappa_binary(a, b)
    L = ["# Validação humana cega da rubrica B (exploratório)", "",
         "Antes de abrir a chave: folhas individuais dos autores e consenso lidos; só depois a chave (`chave_NAO_ABRIR.csv`) foi aberta por este script.", "",
         "**Aviso:** a regra consolidada foi fixada DEPOIS de os autores verem as discordâncias (6 de 30); o consenso coincide com as marcas do Ebenezer. "
         "A taxa de falsos negativos é CONDICIONAL à detecção forte e à amostra construída (20 + 10), não é populacional. Exploratório, sem p-valores.", "",
         "## Concordância entre os autores ANTES do consenso", "",
         f"{acc}/{len(ids)} ({100 * acc / len(ids):.1f}%); kappa de Cohen {'indefinido' if kp is None else format(kp, '.2f')}. Discordâncias: {len(ids) - acc}.", ""]
    if ajustes:
        L += ["## Ajustes ao consenso consolidado", ""] + [f"- `{i}`: {'sim' if n else 'não'} (consolidada) → {'sim' if m else 'não'} (decisão posterior dos autores). {mo}" for i, o, m, mo in ajustes for n in [o]] + [""]
    key = {r["id"]: r for r in csv.DictReader(open(VAL / "chave_NAO_ABRIR.csv", encoding="utf-8", newline=""))}
    assert set(key) == set(ids)
    L += ["## Resultado principal", ""] + _stats(key, cons, "Consenso (com o ajuste dos autores)")
    L += ["## Sensibilidades", ""]
    if ajustes:
        L += _stats(key, cons0, "(i) Consenso consolidado original (sem o ajuste)")
    L += _stats(key, A, "(ii) Marcas do João (mais estritas) tomadas como referência")
    L += _stats(key, B, "(iii) Marcas do Ebenezer tomadas como referência")
    (VAL / "validacao_b_resultados.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    {"extra": cmd_extra, "sheets": cmd_sheets, "score": cmd_score}[sys.argv[1]]()
