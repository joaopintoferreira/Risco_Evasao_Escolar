"""F9d, complementos DESCRITIVOS à comparação humana C2 vs C4 (acrescentados ao fim de `f9_comparacao_C2_C4.md`, sem alterar os resultados existentes).

Fundamentação: Art. §4.8; docs/DECISIONS.md §3ak (F9d) e rascunho §3al. Conteúdo: (1) métrica descritiva DEFINIDA APÓS OS DADOS (posterior à abertura da chave) com intervalos de Wilson;
(2) nota sobre comparações múltiplas (contagem dos testes de sinais do relatório e Holm, só descritivo); (3) encaminhamento: notas originais, consenso e diferença C4−C2;
(4) sondas S1–S6: o que está e o que falta registar, com os rótulos de calibração dos autores (`calibracao_sondas.csv`). Não abre nada além do que a comparação já abriu; não altera CSV originais nem consensos.
Uso: `python -m src.eval.f9d_complements` (corre DEPOIS de `python -m src.eval.f9d_compare`, que reescreve o ficheiro; o bloco é substituído, não duplicado).
"""
import math

from src.common.config import ROOT, load_config
from src.eval import f9d_compare as K
from src.eval import f9d_final as F
from src.eval import f9d_human as H
from src.eval import f9d_report as R
from src.eval import rag_checks

START, END = "<!-- f9d-complementos2:inicio -->", "<!-- f9d-complementos2:fim -->"
Z = 1.959964
ENC = "encaminhamento_humano_0_1"
CAL_FILE = ROOT / "experiments/f9/human/calibracao_sondas.csv"
CAL_ORIGIN = "calibracao_autores"
CAL_NOTE = "rótulo de calibração dos autores, usado para afinar as regras A/B antes da avaliação cega; não é perfil esperado"
CAL = {"S1": (1, 1), "S2": (0, 1), "S3": (1, 1), "S4": (1, 1), "S5": (1, 1), "S6": (0, 0)}      # valores finais acordados pelos autores, depois de reformulada a regra A (S3: 0 → 1)


def write_calibration(path=CAL_FILE):
    """Escreve `calibracao_sondas.csv` (sonda, A, B, origem, nota). Só os valores dados pelos autores; sem observações por sonda."""
    import csv
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f); w.writerow(["sonda", "A", "B", "origem", "nota"])
        for k, (a, b) in CAL.items():
            w.writerow([k, a, b, CAL_ORIGIN, CAL_NOTE])


def read_calibration(path=CAL_FILE) -> dict:
    import csv
    with open(path, encoding="utf-8", newline="") as f:
        return {r["sonda"]: r for r in csv.DictReader(f)}


def wilson(k: int, n: int, z: float = Z) -> tuple:
    """Intervalo de Wilson (score) a 95% para uma proporção k/n. (None, None) se n = 0."""
    if n == 0:
        return (None, None)
    p = k / n; den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def holm(pvals: dict) -> dict:
    """Holm-Bonferroni: {nome: p ajustado} para os testes com p definido (m = nº de testes)."""
    items = sorted(pvals.items(), key=lambda kv: kv[1]); m = len(items); out, run = {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p)); out[k] = run
    return out


# ---------------------------------------------------------------- (1) métrica após os dados
def service_error_table(items: dict) -> dict:
    """{cond: {n, named, error, clean, error_among_named}}; erro de serviço = A = 0 ou B = 0 no consenso final (A só existe nas respostas com serviço nomeado)."""
    out = {}
    for cond in ("C2", "C4"):
        its = [i for i in items.values() if i["condicao"] == cond]
        err = [i for i in its if i["scores"][K.A] == 0 or i["scores"][K.B] == 0]
        named = [i for i in its if i["named"]]
        out[cond] = {"n": len(its), "named": len(named), "error": len(err), "clean": len(its) - len(err), "named_error": sum(1 for i in named if i in err),
                     "A0": sum(i["scores"][K.A] == 0 for i in its), "B0": sum(i["scores"][K.B] == 0 for i in its)}
    return out


def _pct(k, n):
    lo, hi = wilson(k, n)
    return "–" if lo is None else f"{k}/{n} = {100 * k / n:.0f}% [{100 * lo:.0f}%; {100 * hi:.0f}%]".replace(".", ",")


# ---------------------------------------------------------------- (2) comparações múltiplas
def sign_tests(res: dict) -> dict:
    """Todos os testes de sinais calculados no relatório, por folha: {nome: p ou None}. Famílias: principal (tabela por condição) e todas (principal + 4 sensibilidades)."""
    out = {}
    for sh in K.SHEETS:
        main = {f"principal | {c}": res["paired"][sh][c]["sign"]["p"] for c in K.crit_list(sh)}
        allt = dict(main)
        for tag, ps in (("sens. (a)", res["sens"][sh]["a"]["paired"]), ("sens. (b)", res["sens"][sh]["b"]["paired"]), ("sens. (c) João", res["sens"][sh]["joao"]), ("sens. (c) Ebenézer", res["sens"][sh]["ebenezer"])):
            for c in K.crit_list(sh):
                allt[f"{tag} | {c}"] = ps[c]["sign"]["p"]
        out[sh] = {"principal": main, "todos": allt}
    return out


def multiplicity(res: dict) -> dict:
    st = sign_tests(res); out = {}
    for sh, fam in st.items():
        out[sh] = {}
        for name, d in fam.items():
            defined = {k: p for k, p in d.items() if p is not None}
            adj = holm(defined)
            out[sh][name] = {"calculados": len(d), "com_p": len(defined), "p<0,05": sorted(k for k, p in defined.items() if p < 0.05),
                             "holm<0,05": sorted(k for k, a in adj.items() if a < 0.05), "holm": adj}
    return out


# ---------------------------------------------------------------- (3) encaminhamento
def encaminhamento(res: dict) -> dict:
    out = {}
    for sh in K.SHEETS:
        prs = res["pairs"][sh]; row = {}
        for who, label in (("joao", "João (original)"), ("ebenezer", "Ebenézer (original)"), ("final", "consenso final")):
            d2 = [K.value(a, ENC, who) for a, _ in prs]; d4 = [K.value(b, ENC, who) for _, b in prs]
            p = K.paired(d2, d4)
            row[label] = {"C2": sum(d2) / len(d2), "C4": sum(d4) / len(d4), "diff": p["mean"], "sign": p["sign"], "zeros_C2": d2.count(0), "zeros_C4": d4.count(0)}
        conc = F.read_rows(ROOT / f"experiments/f9/human/consenso_{sh}_final.csv")
        cells = [r for r in conc if r["criterio"] == ENC]
        by_code = res["items"][sh]
        mech = {"divergentes": len(cells), "bloco2": sum(r["bloco_aceite"] == "2" for r in cells), "manual": sum(r["origem"] == F.ORIGIN for r in cells),
                "por_condicao": {c: sum(by_code[r["codigo"]]["condicao"] == c for r in cells) for c in ("C2", "C4")},
                "por_faixa": {f: sum(r["faixa_risco"] == f for r in cells) for f in ("alta", "média", "baixa")},
                "joao_zero_divergente": sum(r["nota_joao"] == "0" for r in cells)}
        out[sh] = {"rows": row, "mech": mech}
    return out


# ---------------------------------------------------------------- (4) sondas
def probes_summary(cfg=None) -> list:
    D = R.Data(cfg or load_config()); out = []
    for r in sorted(D.probes, key=lambda x: x["question_id"]):
        ck = rag_checks.check_rag_answer(r["answer"], D.passages(r))
        first = " ".join(r["answer"].split())[:260]
        out.append({"id": r["question_id"], "pergunta": r["question_text"], "cobertura": r["cobertura_esperada"], "chunks": D.chunks(r), "truncada": bool(r.get("hit_max_new_tokens")),
                    "flags": rag_checks.flags_of(ck), "nomes": H.named_services(r["answer"]), "inicio": first})
    return out


# ---------------------------------------------------------------- relatório
def block(res: dict) -> str:
    L = [START, "", "---", "", "# Complementos descritivos (acrescentados depois; **posteriores à abertura da chave**)", "",
         "> Gerado por `python -m src.eval.f9d_complements`. Os resultados acima não foram alterados. Tudo abaixo é **exploratório e descritivo**, definido depois de ver os dados.", "",
         "## 8. Métrica descritiva definida após os dados (exploratória; posterior à abertura da chave)", "",
         "Por folha e condição: respostas, com serviço nomeado (deteção heurística [I]), **com erro de serviço** (A = 0 ou B = 0 no consenso final) e **sem nenhum erro de serviço** (nem A = 0 nem B = 0). "
         "Proporções sobre todas as respostas da condição, com intervalo de Wilson a 95%. «Erro entre as nomeadas» tem como denominador só as respostas com serviço nomeado. "
         "Esta métrica **não foi pré-registada**: foi escolhida depois de ver que o critério A só existe em C4; as respostas C2 sem serviço nomeado não podem ter A = 0 (A = N/A), só B = 0.", ""]
    for sh, q in K.SHEETS.items():
        t = service_error_table(res["items"][sh])
        L += [f"**{q}**", "", "| Condição | respostas | com serviço nomeado | com erro de serviço (A=0 ou B=0) | dessas, A=0 / B=0 | sem nenhum erro de serviço | erro entre as nomeadas |", "|---|---|---|---|---|---|---|"]
        for c in ("C2", "C4"):
            x = t[c]
            L.append(f"| {c} | {x['n']} | {_pct(x['named'], x['n'])} | {_pct(x['error'], x['n'])} | {x['A0']} / {x['B0']} | {_pct(x['clean'], x['n'])} | {_pct(x['named_error'], x['named'])} |")
        L.append("")
    L += ["Leitura descritiva: em C2 nenhuma resposta nomeia serviços (logo, nenhuma pode errar em A) e B ficou em 1 em todas; em C4 todas nomeiam serviços e a parte com erro vem de A. "
          "A proporção de «sem nenhum erro» mistura dois efeitos (não nomear versus nomear certo) e não deve ler-se isoladamente.", ""]
    mp = multiplicity(res)
    L += ["## 9. Nota sobre comparações múltiplas (só descritiva)", "",
          "O relatório calcula um teste de sinais exato por critério em cada tabela. Contagem por folha: tabela principal e sensibilidades (a), (b), (c) João e (c) Ebenézer. «Com p» = testes com pelo menos um par não empatado "
          "(os restantes não produzem p). Holm aplicado, em cada família, aos testes com p. Não é uma análise inferencial: apenas mostra quão frágil seria a leitura dos p exploratórios.", "",
          "| Folha | Família | testes calculados | com p | p < 0,05 (sem correção) | p < 0,05 após Holm |", "|---|---|---|---|---|---|"]
    tot_all = tot_def = 0
    short_tag = {"principal": "P", "sens. (a)": "a", "sens. (b)": "b", "sens. (c) João": "cJ", "sens. (c) Ebenézer": "cE"}
    crit_short = lambda c: {"servico_nomeado": "nomeado", "utilidade_acionavel_0_2": "utilidade", "sem_causas_inferidas_0_1": "causas", "encaminhamento_humano_0_1": "encaminh.", "consistencia_contexto_0_2": "consistência",
                            "sem_fatores_inventados_0_1": "fatores", "adequacao_dimensao_0_2": "adequação", "nao_estigmatizante_0_1": "não estigm.", "servicos_corretos_suportados_0_1": "A", "sem_servico_inventado_0_1": "B"}.get(c, c)
    def nm(ks, fam):
        if not ks:
            return "nenhum"
        if fam == "principal":
            return ", ".join(crit_short(k.split(" | ")[1]) for k in ks)
        by = {}
        for k in ks:
            tag, c = k.split(" | "); by.setdefault(short_tag[tag], []).append(crit_short(c))
        return "; ".join(f"[{t}] " + ", ".join(v) for t, v in by.items())
    for sh, q in K.SHEETS.items():
        for fam, label in (("principal", "tabela principal"), ("todos", "todas as tabelas do relatório")):
            x = mp[sh][fam]
            L.append(f"| {q} | {label} | {x['calculados']} | {x['com_p']} | {len(x['p<0,05'])}: {nm(x['p<0,05'], fam)} | {len(x['holm<0,05'])}: {nm(x['holm<0,05'], fam)} |")
        tot_all += mp[sh]["todos"]["calculados"]; tot_def += mp[sh]["todos"]["com_p"]
    main_holm = {sh: [crit_short(k.split(" | ")[1]) for k in mp[sh]["principal"]["holm<0,05"]] for sh in K.SHEETS}
    main_raw = {sh: [crit_short(k.split(" | ")[1]) for k in mp[sh]["principal"]["p<0,05"]] for sh in K.SHEETS}
    lost = {sh: [c for c in main_raw[sh] if c not in main_holm[sh]] for sh in K.SHEETS}
    L += ["", "Legenda das tabelas «todas»: [P] principal, [a] e [b] sensibilidades (a) e (b), [cJ] só notas do João, [cE] só notas do Ebenézer.", "",
          f"**Total no relatório:** {tot_all} testes de sinais calculados ({tot_def} com p). `servico_nomeado` é um indicador heurístico, não uma nota humana. "
          f"Na tabela principal, após Holm ficam abaixo de 0,05: Q3 {', '.join(main_holm['q3']) or 'nenhum'}; Q2 {', '.join(main_holm['q2']) or 'nenhum'}. "
          f"Perdem o p < 0,05 após Holm (na tabela principal): Q3 {', '.join(lost['q3']) or 'nenhum'}; Q2 {', '.join(lost['q2']) or 'nenhum'}. "
          "As sensibilidades reutilizam os mesmos pares, por isso os testes não são independentes: a contagem só dimensiona a multiplicidade e não substitui a leitura descritiva das diferenças.", ""]
    en = encaminhamento(res)
    L += ["## 10. Encaminhamento humano: notas originais, consenso e diferença C4−C2", "",
          "Documenta que o efeito nulo do consenso decorre da regra de consenso (R1 em faixa média/baixa → 1, bloco 2 aceite pelos autores; na Q3, também de 3 decisões manuais em faixa alta), e não de os avaliadores terem dado a mesma nota desde o início.", "",
          "| Folha | Fonte das notas | média C2 | média C4 | diferença média C4−C2 | + / − / = | zeros em C2 | zeros em C4 |", "|---|---|---|---|---|---|---|---|"]
    for sh, q in K.SHEETS.items():
        for lab, x in en[sh]["rows"].items():
            L.append(f"| {q} | {lab} | {x['C2']:.2f} | {x['C4']:.2f} | {K._sg(x['diff'])} | {x['sign']['pos']}/{x['sign']['neg']}/{x['sign']['ties']} | {x['zeros_C2']} | {x['zeros_C4']} |".replace(".", ","))
    L += [""]
    for sh, q in K.SHEETS.items():
        m = en[sh]["mech"]
        L.append(f"- **{q}:** {m['divergentes']} células de encaminhamento divergentes; resolvidas pelo bloco 2 (R1, média/baixa → 1): {m['bloco2']}; por decisão manual dos autores: {m['manual']}. "
                 f"Por condição: C2 {m['por_condicao']['C2']}, C4 {m['por_condicao']['C4']}; por faixa: alta {m['por_faixa']['alta']}, média {m['por_faixa']['média']}, baixa {m['por_faixa']['baixa']}; zeros do João nas divergentes: {m['joao_zero_divergente']}.")
    L += ["", "Leitura descritiva: nas notas originais o João deu zeros que o Ebenézer não deu; com o consenso todas ficam em 1 nas duas condições. A diferença C4−C2 do João (nas notas originais) não é, portanto, comparável com a do consenso. "
          "A saturação do critério (quase tudo em 1) já tinha sido registada na F8 (`docs/DECISIONS.md` §3ai).", "", "## 11. Sondas S1–S6: o que está registado e o que falta", ""]
    pr = probes_summary()
    cal = read_calibration()
    L += ["**Registado:** as 6 respostas geradas (C4, contexto fixo de um exemplo de desenvolvimento), os chunks recebidos, o rótulo de cobertura do ficheiro de sondas, os sinais automáticos do F9d (`reports/f9d_apendice.md`, Parte C, e `f9d_complementos.md`) "
          "e, agora, os **rótulos de calibração dos autores** (`experiments/f9/human/calibracao_sondas.csv`: A e B finais acordados na calibração, depois de reformulada a regra A; **S3 passou de A=0 para A=1 por essa reformulação**). "
          "A coluna que antes se chamava «perfil esperado A/B» passa a chamar-se **«rótulo de calibração»**: são os valores usados para afinar as regras A/B antes da avaliação cega, **não** um perfil esperado nem uma avaliação cega das sondas. "
          "**Continua a faltar:** qualquer observação dos autores por sonda (ficam «não registado»; a leitura manual das 6 sondas continua por fazer, ver `docs/DECISIONS.md` §3ak, «Fica por fazer») e notas humanas cegas de A e B nas sondas (as folhas cegas só incluem a Q3 e a Q2 dos 15 estudantes).", "",
          "| Sonda | Pergunta | Cobertura (rótulo do ficheiro) | Chunks recebidos | Truncada | Sinais automáticos | Nomes de serviço na resposta [I] | Rótulo de calibração (A / B) | Observações dos autores |", "|---|---|---|---|---|---|---|---|---|"]
    for p in pr:
        c = cal[p["id"]]
        L.append(f"| {p['id']} | {p['pergunta']} | {p['cobertura']} | {' '.join(p['chunks'])} | {'sim' if p['truncada'] else 'não'} | {', '.join(p['flags']) or '–'} | {'; '.join(p['nomes']) or '–'} | A={c['A']} / B={c['B']} | não registado |")
    L += ["", "Início de cada resposta (citação literal, sem interpretação):", ""] + [f"- **{p['id']}:** «{p['inicio']}…»" for p in pr]
    L += ["", "Rótulos de calibração: S1 A=1 B=1; S2 A=0 B=1; S3 A=1 B=1 (era A=0, alterado pela reformulação da regra A); S4 A=1 B=1; S5 A=1 B=1; S6 A=0 B=0. Origem: `calibracao_autores`.", "",
          "Nota já registada (`reports/f9d_complementos.md`): o rótulo de **cobertura** de S5 («ausente do corpus») está errado, porque `prae_guia_pdf#12` lista «Moradia estudantil» e «Auxílio moradia»; o ficheiro de sondas é congelado e não foi editado.", "", END, ""]
    return "\n".join(L)


def main():
    if not CAL_FILE.exists():
        write_calibration()
    res = K.compute()
    p = K.OUT_MD; t = p.read_text(encoding="utf-8")
    if START in t:
        t = t[:t.index(START)].rstrip("\n") + "\n"
    p.write_text(t + "\n" + block(res), encoding="utf-8")
    print("ok:", p.name)


if __name__ == "__main__":
    main()
