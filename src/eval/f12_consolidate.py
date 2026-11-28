"""F12: consolidação dos resultados para o relatório (tabelas; sem prosa final; sem novas gerações; sem abrir o hold-out).

Fundamentação: CLAUDE.md §10 (F12), §12; docs/DECISIONS.md §3an. Marcas: [V] = valor lido de um ficheiro de dados (CSV, JSON, logs, folhas) ou recalculado a partir deles com o código do
repositório, agora; [R] = copiado de texto de um relatório ou documento, não recalculado. Cada tabela indica o ficheiro de origem e o último commit que o alterou.
O hold-out NÃO é reaberto: os números do hold-out são lidos de `reports/f2_holdout_results.json`, gravado na abertura única de 23/10/2026.
Gera `reports/f12_resultados_consolidados.md`. Uso: `python -m src.eval.f12_consolidate`.
"""
import json
import subprocess
from collections import Counter

import pandas as pd

from src.common.config import ROOT, load_config

REPORT = "reports/f12_resultados_consolidados.md"
COND8 = ["C0", "C1", "C2", "C2b", "C3"]
SHORT_CRIT = {"consistencia_contexto_0_2": "consistência (0–2)", "sem_fatores_inventados_0_1": "sem fatores inventados (0/1)", "adequacao_dimensao_0_2": "adequação à dimensão (0–2)",
              "nao_estigmatizante_0_1": "não estigmatizante (0/1)", "encaminhamento_humano_0_1": "encaminhamento (0/1)", "sem_causas_inferidas_0_1": "sem causas inferidas (0/1)"}


def commit_of(*paths: str) -> str:
    out = []
    for p in paths:
        h = subprocess.run(["git", "log", "-1", "--format=%h", "--", p], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        out.append(f"`{p}` (commit {h or 'não versionado'})")
    return "; ".join(out)


def f(x, d=3) -> str:
    return "–" if x is None else f"{x:.{d}f}".replace(".", ",")


def pf(p) -> str:
    return "–" if p is None else ("<0,001" if p < 0.001 else f(p))


def sg(x, d=3) -> str:
    return "–" if x is None else f"{x:+.{d}f}".replace(".", ",")


def table(head: list, rows: list) -> list:
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows] + [""]


# ---------------------------------------------------------------- A. classificador
def sec_classifier() -> list:
    L = ["## A. Classificador (F2)", "", "### A1. Seleção de modelo, cenário S2, conjunto M2 (CV estratificada de 5 folds no treino, n = 3 539; limiar F2 e limiar F1)", "",
         f"Fonte: {commit_of('reports/f2_model_comparison.csv')}. [V] lido do CSV. RF e XGB desta tabela são as versões **antes do ajuste** (F2b); as ajustadas entram em A2. "
         "O limiar F2 prioriza o recall; o limiar F1 maximiza o F1. Profundidades DT-2 a DT-6.", ""]
    d = pd.read_csv(ROOT / "reports/f2_model_comparison.csv"); d = d[(d.scenario == "S2") & (d.feature_set == "M2")]
    L += table(["Modelo", "AUC", "PR-AUC", "Precisão (limiar F2)", "Recall (limiar F2)", "F1 (limiar F2)", "F1 (limiar F1)"],
               [[r.model + (" **(escolhido, profundidade 5)**" if r.model == "DT-5" else ""), f(r.auc), f(r.pr_auc), f(r.precision), f(r.recall), f(r.f1), f(r.f1opt_f1)] for r in d.itertuples()])
    L += ["### A2. Margem D3: árvore de profundidade 5 contra as referências ajustadas (OOF, em pontos; IC 95% por bootstrap)", "",
          f"Fonte: {commit_of('reports/f2_margin_tuned_S2_M2_DT5.csv', 'reports/f2_tuning_summary.json')}. [V] lido. Melhor referência pela regra declarada antes (maior PR-AUC OOF): "
          f"**{json.load(open(ROOT / 'reports/f2_tuning_summary.json'))['best_reference']}**. Margem decidida **X = 5 pp** em recall e F1 [R: DECISIONS §2, D3; escolhida depois de ver os resultados (post hoc); "
          "com X = 3 pp a árvore falha 2 de 4 verificações, DECISIONS linha 40].", ""]
    m = pd.read_csv(ROOT / "reports/f2_margin_tuned_S2_M2_DT5.csv")
    L += table(["Referência", "Convenção de limiar", "Δ recall (IC)", "Δ F1 (IC)", "Δ AUC", "Δ PR-AUC"],
               [[r.reference + (" (melhor)" if r.is_best_ref else ""), r.convention, f"{sg(100 * r.d_recall, 1)} [{sg(100 * r.d_recall_ci_lo, 1)}; {sg(100 * r.d_recall_ci_hi, 1)}]",
                 f"{sg(100 * r.d_f1, 1)} [{sg(100 * r.d_f1_ci_lo, 1)}; {sg(100 * r.d_f1_ci_hi, 1)}]", sg(r.d_auc), sg(r.d_pr_auc)] for r in m.itertuples()])
    h = json.load(open(ROOT / "reports/f2_holdout_results.json")); reg = json.load(open(ROOT / "data/processed/holdout_opened.json"))
    L += ["### A3. Resultado final no hold-out (aberto UMA vez)", "",
          f"Fonte: {commit_of('reports/f2_holdout_results.json', 'data/processed/holdout_opened.json')}. [V] **lido** do JSON gravado na abertura (aberto em {reg['opened_at_utc']}, árvore limpa no commit "
          f"`{reg['git_commit'][:7]}`); **não recalculado**: o hold-out não é reaberto. Modelo, limiares e faixas fixados antes (`configs/config.yaml`).", ""]
    L += table(["n", "Dropout", "Prevalência", "AUC", "PR-AUC"], [[h["n"], h["n_dropout"], f(h["prevalence"]), f(h["auc"]), f(h["pr_auc"])]])
    L += table(["Limiar", "Valor", "Precisão", "Recall", "F1", "Previstos positivos"], [[k, f(v["threshold"]), f(v["precision"]), f(v["recall"]), f(v["f1"]), v["n_pred_pos"]] for k, v in h["thresholds"].items()])
    L += table(["Faixa", "n", "Dropout", "Taxa no hold-out (IC 95%)", "Taxa OOF no treino", "OOF dentro do IC"],
               [[k, v["n"], v["n_dropout"], f"{f(v['taxa_holdout'])} [{f(v['ic95'][0])}; {f(v['ic95'][1])}]", f(v["taxa_oof_treino"]), "sim" if v["oof_dentro_do_ic"] else "não"] for k, v in h["bands"].items()])
    L += [f"Critério declarado antes: taxas crescentes = {h['criterio']['taxas_crescentes']}; OOF dentro do IC nas três faixas = {h['criterio']['oof_dentro_do_ic_em_todas']}; faixas mantêm-se = {h['criterio']['faixas_mantêm-se']}. "
          "Prevalência real 32,1% (a página da UCI e o artigo, Tabela 1, falam em «forte desbalanceamento»: o desbalanceamento é moderado). **A sensibilidade excluindo Enrolled (D2) não foi calculada.**", ""]
    return L


# ---------------------------------------------------------------- B. distribuições
def sec_distributions(cfg: dict, core) -> list:
    from src.dimension.build_f5 import compute_all
    s = compute_all(cfg)["students"]
    k = "B1_eps05_N10"
    fv = pd.read_csv(ROOT / "reports/f5_variants.csv"); fv = fv[fv.variant == "B1_eps05_N10"]
    from_csv = {(r.dimension, r.band): int(r.n_students) for r in fv.itertuples()}
    mine = {(d_, b_): int(n) for (d_, b_), n in s.groupby([k, "band"]).size().items()}
    assert {kk: v for kk, v in from_csv.items() if v} == mine, "contagens recalculadas diferem de reports/f5_variants.csv"
    L = ["## B. Distribuição das dimensões e das faixas", "", "### B1. Conjunto de treino (n = 3 539), dimensão B1 (eps 0,05; N = 10 pp) por faixa", "",
         f"Fonte: recalculado com `compute_all` (`src/dimension/build_f5.py`) sobre o treino; faixas pelos cortes de `configs/config.yaml`. [V]. Conferido com {commit_of('reports/f5_variants.csv', 'data/processed/band_rates_oof.json')}. "
         "Só treino: nenhum registo do hold-out.", ""]
    ct = pd.crosstab(s[k], s["band"]).reindex(index=["academica", "financeira", "mista", "sem_fator"], columns=["baixa", "média", "alta"], fill_value=0)
    L += table(["Dimensão", "baixa", "média", "alta", "Total"], [[i, *[int(ct.loc[i, c]) for c in ct.columns], int(ct.loc[i].sum())] for i in ct.index] + [["**Total**", *[int(ct[c].sum()) for c in ct.columns], int(ct.values.sum())]])
    br = json.load(open(ROOT / "data/processed/band_rates_oof.json"))["faixas"]
    L += table(["Faixa (treino)", "n", "Dropout", "Taxa OOF observada (IC 95%)"],
               [[k2, v["n"], v["n_dropout"], f"{f(v['taxa_observada'])} [{f(v['ic95'][0])}; {f(v['ic95'][1])}]"] for k2, v in br.items()])
    L += ["Leitura de T2 (a árvore separa acadêmico de financeiro?) como **resultado**: risco financeiro dominante existe, mas é raro (178 de 3 539) e o estrato `mista` só ocorre em faixa alta (46). "
          "Em faixa baixa há 23 estudantes de dimensão financeira (DECISIONS §3p).", ""]
    st = list(core.students.values())
    L += ["### B2. Os 30 perfis de demonstração (amostra congelada, por estratos; **não é representativa do treino**)", "",
          f"Fonte: {commit_of('experiments/f8/sample.json', 'data/demo/profile_names.json')} e a coluna `Target` do CSV nas posições de treino. [V]. "
          "A amostra foi escolhida **por estratos** de faixa × dimensão: estas proporções não são acurácia nem prevalência.", ""]
    strata = sorted({x["stratum"] for x in st}, key=lambda t: (["alta", "media", "baixa"].index(t.split("|")[0]), t))
    cnt = Counter((x["stratum"], core.outcomes[x["id"]]) for x in st)
    L += table(["Estrato (faixa|dimensão)", "Perfis", "Dropout", "Graduate", "Enrolled"],
               [[t, sum(1 for x in st if x["stratum"] == t), cnt[(t, "Dropout")], cnt[(t, "Graduate")], cnt[(t, "Enrolled")]] for t in strata]
               + [["**Total**", len(st), *[sum(1 for o in core.outcomes.values() if o == k2) for k2 in ("Dropout", "Graduate", "Enrolled")]]])
    return L


# ---------------------------------------------------------------- C. F8 humana
def sec_f8(cfg: dict) -> list:
    from src.eval import f8_human as H
    from src.eval import f8_pos
    from src.eval.f8_sample import load_frozen
    d = H.load_all(); items = H.attach(d["items"], H.load_consensus(d["items"]), H.load_revised(d["items"]))
    src8 = commit_of('experiments/f8/human/avaliacao_joao.csv', 'experiments/f8/human/avaliacao_Ebenezer.csv', 'experiments/f8/human/conciliacao_consenso.csv', 'experiments/f8/blind_key/chave.csv')
    L = ["## C. Avaliação humana da F8 (cega, dois autores)", "",
         f"Fonte: {src8}. "
         "[V] recalculado com `src/eval/f8_human.py`. Desenho: 15 estudantes × 5 condições = 75 itens por avaliador, uma pergunta por item (Q1/Q2/Q3 alternadas), sem testes estatísticos (n = 15 por condição); "
         "ver `reports/f12_prompts_identicos.md` para o n efetivo (51 respostas distintas em 75).", "", "### C1. Rubrica e concordância entre avaliadores", "", f"Fonte: {src8}. [V].", ""]
    ag = H.agreement(items)
    L += table(["Critério", "Escala", "Concordância exata", "Divergências", "κ"],
               [[SHORT_CRIT[c], f"0–{H.CRITERIA[c]}", f"{100 * v['exact']:.0f}%", v["n_diff"], f"{f(v['kappa'], 2)} ({v['kind']})" if v["kappa"] is not None else "não calculável (avaliador constante)"] for c, v in ag.items()])
    L += ["Na conciliação a nota final de cada célula é a dos dois quando concordaram, ou a decidida pelos autores nas 42 linhas divergentes (regras R1–R5, `experiments/f8/human/regras_consenso.md`). "
          "**A nota de encaminhamento saturou (média 1,00 em quatro condições) e não discrimina condições** [R: DECISIONS §3ai].", ""]
    L += ["### C2. Médias por condição (consenso final; C0 sem contexto; C3 = contexto trocado e C2b = sem comportamento são os controlos)", "", f"Fonte: {src8}. [V].", ""]
    mc = H.means_by_condition(items, "consenso")
    L += table(["Condição"] + [SHORT_CRIT[c] for c in H.CRITERIA] + ["Total (0–8)"], [[c + (" (controlo)" if c in ("C0", "C2b", "C3") else ""), *[f(mc[c][k], 2) for k in H.CRITERIA], f(mc[c]["total"], 2)] for c in COND8])
    L += ["### C3. C2 contra cada outra condição (por estudante e critério; consenso; ganha/empata/perde = C2 melhor/igual/pior; n = 15, sem teste de significância)", "", f"Fonte: {src8}. [V].", ""]
    rows = []
    for o in ("C0", "C1", "C2b", "C3"):
        cmp_ = H.compare(items, "consenso", o)
        rows.append([f"C2 − {o}"] + [f"{sg(cmp_[k]['diff'], 2)} ({cmp_[k]['ganha']}/{cmp_[k]['empata']}/{cmp_[k]['perde']})" for k in H.CRITERIA])
    L += table(["Comparação"] + [SHORT_CRIT[c] for c in H.CRITERIA], rows)
    L += ["**Controlos (leitura descritiva):** C3 (contexto de outro estudante) pontua muito abaixo de C2 em consistência e adequação, isto é, a resposta segue o contexto recebido e não só a pergunta; "
          "C2 − C2b é pequeno (o texto de comportamento acrescenta pouco sobre o contexto na nota de consistência).", ""]
    # D8-B
    sample, donors = load_frozen(cfg)
    aff = {(s_, c, q) for s_, c, q in f8_pos.affected(sample, donors)}
    from src.eval import f8_auto
    from src.eval.runlog import RunLog
    from src.data.catalog import load_catalog
    pc = cfg["f8"]["pos_correcao"]
    res = f8_pos.compare(RunLog(ROOT / pc["repo_log_dir"] / "f8_pos_results.jsonl").ok_records(), f8_auto.load_records(), {x["nome"]: x for x in load_catalog(cfg)})
    L += ["### C4. D8-B (texto «misto» corrigido): antes e depois", "",
          f"Fonte: {commit_of('experiments/f8/pos_correcao/llama31/f8_pos_results.jsonl', 'experiments/f8/pos_correcao/pos_correcao_report.md', 'prompts/behaviors.yaml')}. [V] recalculado com `src/eval/f8_pos.py`. "
          "Só os registos que contêm o texto «misto» foram regerados (6 C2 + 18 C3 = 24). **A versão pós-correção não foi avaliada por humanos**; só heurísticas [I].", ""]
    L += table(["Medida (24 registos afetados)", "Antes (original)", "Depois (pós-correção)"],
               [["Eco de títulos ou termos internos", f"{res['echo_orig']}/{res['n']}", f"{res['echo_new']}/{res['n']}"], ["Registos com defeito novo", "–", f"{res['with_new_defects']}/{res['n']}"],
                ["Critério de sucesso (fixado antes)", "–", "cumprido" if res["success"] else "**não cumprido**"]])
    aff_items = [i for i in items if (i["estudante"], i["condicao"], i["pergunta_id"]) in aff]
    L += [f"Avaliação humana **só das originais** nos itens da folha cega que estão entre os 24 afetados: {len(aff_items)} itens (n muito pequeno)."]
    if aff_items:
        L += [""] + table(["Itens afetados na folha (original)"] + [SHORT_CRIT[c] for c in H.CRITERIA], [[f"n = {len(aff_items)}", *[f(sum(H.view_value("consenso", i, c) for i in aff_items) / len(aff_items), 2) for c in H.CRITERIA]]])
    else:
        L += [""]
    return L


# ---------------------------------------------------------------- D. F9
def sec_f9(cfg: dict) -> list:
    from src.eval import f9d_compare as K
    from src.eval import f9d_complements as X
    L = ["## D. RAG (F9)", "", "### D1. Recuperação: BM25 contra denso, 24 consultas de validação (mais 5 armadilhas, fora do MRR@5), índice primário, máx. 2 por fonte", ""]
    r = json.load(open(ROOT / "reports/f9b_retrieval_results.json"))
    rows = [t for t in r["tabela"] if t["indice"] == "primario" and t["max_por_fonte"] == 2]
    L += [f"Fonte: {commit_of('reports/f9b_retrieval_results.json')}. [V] lido. Corpus de {r['n_chunks']} chunks ({r['n_chunks_primario']} no índice primário).", ""]
    L += table(["Recuperador", "Consulta", "recall@1", "recall@3", "recall@5", "MRR@5"],
               [[t["recuperador"], {"pergunta+frase": "pergunta + frase da dimensão", "so_pergunta": "só a pergunta"}[t["consulta"]], f(t["recall@1"]), f(t["recall@3"]), f(t["recall@5"]), f(t["MRR@5"])] for t in rows])
    g = r["regra"]
    L += [f"**Regra pré-registada** (escolha pelo MRR@5, margem ≥ {f(g['margem'], 2)}; consulta pergunta + frase): MRR@5 BM25 = {f(g['MRR@5_bm25'])}; denso = {f(g['MRR@5_denso'])}; diferença = {f(g['diferenca'])}, "
          f"IC 95% por bootstrap [{f(g['ic95_diferenca_bootstrap'][0])}; {f(g['ic95_diferenca_bootstrap'][1])}] → **escolhido: {g['escolhido']}** [V]. O denso, mais alto em MRR@5 mas abaixo da margem, **foi rejeitado** pela regra. "
          f"Chunks truncados no denso: {r['denso_chunks_truncados']} de {r['n_chunks']} [V].", ""]
    i = json.load(open(ROOT / "reports/f9b_independent_results.json")); a = i["agregado_primario"]
    L += ["### D2. Consultas independentes (escritas à parte; BM25, índice primário, só a pergunta, top-3, máx. 2 por fonte)", "",
          f"Fonte: {commit_of('reports/f9b_independent_results.json')}. [V] lido. {i['n_total']} consultas ({i['n_respondiveis']} respondíveis, {i['n_fora_do_corpus']} fora do corpus); "
          f"agregado do índice primário sobre n = {a['n']} consultas alcançáveis. IC 95% entre parênteses.", ""]
    L += table(["Medida", "Valor", "IC 95%"], [[k, f(a[k]["valor"]), f"[{f(a[k]['ic95'][0])}; {f(a[k]['ic95'][1])}]"] for k in ("recall@1", "recall@3", "recall@5", "MRR@5")])
    L += ["**As consultas independentes dão MRR@5 bem inferior ao das consultas de validação** (0,50 contra 0,81 a 0,89): as consultas de validação foram usadas para escolher e afinar o recuperador (emendas E1 a E3), "
          "as independentes não [R: DECISIONS §3ak].", ""]
    res = K.compute(cfg); mult = X.multiplicity(res); sv = {sh: X.service_error_table(res["items"][sh]) for sh in K.SHEETS}
    L += ["### D3. Avaliação humana C2 contra C4 (Q3 e Q2; 15 estudantes por folha; consenso final; **exploratória, sem critério pré-registado**)", "",
          f"Fonte: {commit_of('experiments/f9/human/consenso_q3_final.csv', 'experiments/f9/human/consenso_q2_final.csv', 'experiments/f9/blind_key/chave_q3.csv', 'experiments/f9/human/f9_comparacao_C2_C4.json')}. "
          "[V] recalculado com `src/eval/f9d_compare.py` e `src/eval/f9d_complements.py`. Diferença = C4 − C2 em pares por estudante; IC por bootstrap percentil (10 000, semente 42); "
          "sinais = pares com C4 melhor / pior / igual; p = teste de sinais exato bilateral **sem correção**; p Holm = Holm dentro da tabela principal da folha (testes com p definido). "
          "`servico_nomeado` é um indicador heurístico [I], não nota humana. **Pares duplicados: ver `reports/f12_prompts_identicos.md` (13 e 14 pares distintos em 15).**", ""]
    for sh, q in (("q3", "Q3"), ("q2", "Q2")):
        main = mult[sh]["principal"]["holm"]
        rows = []
        for c in K.crit_list(sh):
            st, pr = res["stats"][sh][c], res["paired"][sh][c]
            sn = pr["sign"]; key = f"principal | {c}"
            rows.append([c, f"{f(st['C2']['mean'], 2)} (n = {st['C2']['n']})", f"{f(st['C4']['mean'], 2)} (n = {st['C4']['n']})", sg(pr["mean"], 2) if pr["mean"] is not None else "–",
                         f"[{sg(pr['ci'][0], 2)}; {sg(pr['ci'][1], 2)}]" if pr["ci"][0] is not None else "–", f"{sn['pos']}/{sn['neg']}/{sn['ties']}", pf(sn["p"]), pf(main[key]) if key in main else "–"])
        L += [f"**{q}**", ""] + table(["Critério", "C2: média", "C4: média", "Dif. C4−C2", "IC 95%", "+/−/=", "p (sinais)", "p Holm"], rows)
        h = mult[sh]["principal"]
        L += [f"Testes na tabela principal: {h['calculados']} calculados, {h['com_p']} com p; p < 0,05 sem correção: {', '.join(x.split(' | ')[1] for x in h['p<0,05']) or 'nenhum'}; **após Holm: {', '.join(x.split(' | ')[1] for x in h['holm<0,05']) or 'nenhum'}**.", ""]
    L += ["**Métrica descritiva definida depois de abrir a chave** (erro de serviço = A = 0 ou B = 0 no consenso final; todas as respostas da condição no denominador) [V, `service_error_table`]:", ""]
    rows = []
    for sh, q in (("q3", "Q3"), ("q2", "Q2")):
        for cnd in ("C2", "C4"):
            v = sv[sh][cnd]
            rows.append([q, cnd, v["n"], f"{v['named']}/{v['n']}", f"{v['error']}/{v['n']}", f"{v['A0']} / {v['B0']}", f"{v['clean']}/{v['n']}"])
    L += table(["Folha", "Condição", "Respostas", "Com serviço nomeado", "Com erro de serviço", "A=0 / B=0", "Sem nenhum erro de serviço"], rows)
    tot_all = sum(len(mult[sh][fam]["holm"]) for sh in K.SHEETS for fam in ("todos",))
    n_calc = sum(mult[sh]["todos"]["calculados"] for sh in K.SHEETS); n_p = sum(mult[sh]["todos"]["com_p"] for sh in K.SHEETS)
    L += [f"Nas duas folhas e em todas as tabelas do relatório de comparação (principal + 4 sensibilidades): {n_calc} testes de sinais calculados, {n_p} com p [V]. "
          "Em C2 nenhuma resposta nomeia serviços (logo não pode errar em A) e B ficou em 1 em todas; **não há diferença C4−C2 em A** porque A só existe em C4.", ""]
    return L


# ---------------------------------------------------------------- E. adaptação
def sec_adapt(core) -> list:
    from src.eval import f12_adaptation as A
    picks = A.pick_profiles(list(core.students.values()))
    q = core.resolve_question("Q1")
    rows = []
    for d, label in A.DIMS:
        for sid in picks[d]:
            st = core.students[sid]; g = core.generate(sid, q, "C2")
            rows.append([label, core.name_of[sid], f"`{sid}`", st["band"].replace("media", "média"), core.outcome(sid)["label"], g.source.replace("pré-gerada ", ""), f"`{g.prompt_sha256[:12]}…`"])
    return ["## E. Exemplos de adaptação (mesma pergunta Q1; resposta C2 final)", "",
            f"Fonte: {commit_of('reports/f12_adaptacao_exemplos.md')} (respostas completas lá). [V] perfis recalculados com `src.eval.f12_adaptation.pick_profiles` (semente 42; 3 por dimensão; «misto» só tem 2). "
            "O LLM nunca vê o desfecho real. Perfis com o mesmo hash têm o mesmo prompt e, com T = 0, a mesma resposta.", ""] + \
        table(["Dimensão", "Perfil", "Código", "Faixa", "Desfecho real", "Versão da resposta", "Prompt"], rows)


# ---------------------------------------------------------------- lacunas
GAPS = '''## F. Lacunas

### F1. Números que o relatório vai precisar e que ainda não existem

1. **Auditoria de equidade** (CLAUDE.md §7.6, §10 F12): nenhuma métrica por grupo de atributo protegido (por exemplo, recall e taxa de previstos positivos por sexo, estado civil, nacionalidade, faixa etária). Escopo e métricas **não decididos [?]**; é possível com as predições OOF do treino, sem abrir o hold-out.
2. **Calibração** (CLAUDE.md §10, camada de predição): só há a taxa observada por faixa (OOF e hold-out); não há curva de calibração nem Brier.
3. **Estabilidade da explicação entre folds** (CLAUDE.md §10, camada de explicação): a variabilidade entre folds existe só para as métricas (`fold_*_sd` em `reports/f2_model_comparison.csv`), não para a estrutura da árvore (atributo da raiz, caminhos).
4. **Sensibilidade excluindo Enrolled** (D2): `enrolled_mask` existe no código, nenhum resultado foi gerado (primeiro candidato a corte, CLAUDE.md linha 407).
5. **Métrica de contraste intra-estrato contra inter-estrato** (CLAUDE.md §10): só existe a similaridade média entre estudantes por condição (cosseno BoW, `experiments/f8/f8_auto_report.md` §6); falta comparar respostas do mesmo estrato com as de estratos diferentes e a medida com embeddings ou foco temático.
6. **Incerteza e n efetivo na F8**: as médias por condição não têm intervalos e o n nominal (15) conta respostas idênticas (51 distintas em 75). Não há versão do resultado com o n efetivo.
7. **Avaliação humana ausente** para: as 24 respostas pós-correção D8-B, C0R (n = 1) e a Q1 da F9; nenhuma das respostas C4 de Q1 foi pontuada.
8. **Classificador de dimensão por LLM** e comparação com a regra: código existente, nunca executado (DECISIONS §3ab, §3an).
9. **Desempenho do classificador por dimensão e por faixa no hold-out**: não calculado, e não pode ser calculado sem nova abertura (não permitida).
10. **Efeito de C4 sobre a fidelidade ao contexto**: a sobreposição de fatores cai de C2 para C4 (0,44→0,22 na Q3; 0,60→0,18 na Q2) e a consistência humana não piora; a relação entre as duas medidas está por resolver (DECISIONS §3al, item 7).
11. **Códigos do dicionário de variáveis** (sexo, estado civil, binários) ainda [R], por confirmar na fonte pelos autores.
12. **Literatura sobre adaptação do comportamento** por dimensão e faixa [?]; adequação pedagógica dos textos não avaliada com estudantes.
13. **Mapa resultado → seção do artigo** (CLAUDE.md §12): o `README.md` só mapeia etapas.

### F2. Afirmações do CLAUDE.md ou do artigo que os resultados não suportam (ou só suportam em parte)

1. **«Forte desbalanceamento»** (Art. Tabela 1, texto da página da UCI): a prevalência real de Dropout é 32,1% (1:2,1), desbalanceamento moderado (CLAUDE.md §4; A3).
2. **«Dados hipotéticos» da Tabela 4 do artigo** como comportamento esperado: os resultados reais mostram que o cenário B (risco alto financeiro com bom desempenho acadêmico) é raro no treino (178 estudantes de dimensão financeira em 3 539; 121 em faixa alta, B1) e que o estrato «misto» só existe em faixa alta (46 estudantes): a amostra de demonstração tem 2 perfis «misto», ambos de faixa alta (B1).
3. **Hipótese central** («predições distintas fornecidas como contexto fazem o LLM responder de forma distinta e fiel ao contexto»): a F8 suporta a parte «distinta e segue o contexto recebido» (C3 pontua muito abaixo de C2; C2 acima de C0 e C1 em consistência e adequação), **mas** só com n = 15 sem testes, 51 respostas distintas em 75, notas de encaminhamento saturadas e fatores inventados em C2 (média 0,87 em `sem fatores inventados`). A parte «fiel» não é plenamente suportada (ver C2) [?].
4. **Contribuição do texto de comportamento** (CLAUDE.md T5, hipótese do prompt dinâmico): C2 − C2b é pequeno na consistência; o resultado não separa claramente o efeito do comportamento do efeito do contexto.
5. **«RAG reduz a invenção de serviços» (objetivo geral da F9, §3ak):** não é suportado. C2 nunca nomeia serviços; C4 nomeia sempre e erra em A em 6 de 15 (Q3) e 3 de 15 (Q2) respostas. A única diferença com p < 0,05 após Holm é o indicador heurístico de serviço nomeado e, na Q3, a utilidade; «sem causas inferidas» não resiste a Holm (DECISIONS §3al, item 5a).
6. **Árvore comparável aos modelos de conjunto** (Art. §4.2): só dentro da margem de 5 pp, escolhida depois de ver os resultados; com 3 pp falha 2 de 4 verificações (DECISIONS §2, D3).
7. **«Faixa alta = risco elevado»** para o encaminhamento humano é interpretação do projeto, não afirmação do artigo (DECISIONS §3r).
8. **SHAP** (CLAUDE.md §2, Tabela 3 do artigo, para modelos de referência): não foi implementado nem instalado.
9. **Representatividade** (Art. §4.2, §4.8): dados de um instituto politécnico português e materiais da UFSC; a avaliação do RAG usa um cenário simulado, não estudantes reais.
10. **CLAUDE.md §6** («achados exploratórios»): números descartáveis, **não** foram usados aqui; os resultados reais de T2 estão em B1 (o resultado equivalente real está em B1).
'''


def build(cfg: dict | None = None) -> str:
    cfg = cfg or load_config()
    from src.app.__main__ import build_core
    core = build_core("replay")
    head = ["# F12: resultados consolidados (tabelas para o relatório)", "",
            "> Gerado por `python -m src.eval.f12_consolidate`. **Só tabelas e números; sem prosa final, sem novas gerações, sem abrir o hold-out.** "
            "**[V]** = lido de um ficheiro de dados ou recalculado a partir dele agora com o código do repositório; **[R]** = copiado de texto de um relatório ou documento (não recalculado). "
            "Cada tabela indica o ficheiro de origem e o último commit que o alterou.", ""]
    return "\n".join(head + sec_classifier() + sec_distributions(cfg, core) + sec_f8(cfg) + sec_f9(cfg) + sec_adapt(core) + [GAPS])


def main():
    (ROOT / REPORT).write_text(build(), encoding="utf-8")
    print("escrito", REPORT)


if __name__ == "__main__":
    main()
