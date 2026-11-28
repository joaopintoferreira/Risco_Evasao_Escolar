"""F10/F11: camada Gradio fina sobre `DemoCore`. Três separadores: Estudante, Avaliador, Teste do mecanismo (o modo live e o formulário «Novo caso» não fazem parte da entrega, §3an).

Fundamentação: CLAUDE.md §15. Sem login, sem persistência, sem share link por omissão, sem telemetria do Gradio. Toda a lógica está em core.py.
"""
import os

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")   # nada é enviado a serviços externos

import gradio as gr  # noqa: E402

from src.app.core import CONDITIONS, HUMAN_EVAL_NOTE, AppError, DemoCore, cond_label  # noqa: E402
from src.llm.hf_backend import redact  # noqa: E402

REPLAY_BANNER = "⚠️ **Modo replay:** as respostas são **pré-geradas** (experimentos F8 e F9, Llama 3.1 8B, temperatura 0); nenhum modelo está a correr."
LIVE_BANNER = "Modo live: as respostas são geradas agora pelo modelo (Llama 3.1 8B, NF4)."   # só para testes; a entrega usa o replay
OUTCOME_NOTE = ("O LLM nunca vê este desfecho (só recebe a predição e o contexto). A amostra de 30 perfis foi escolhida por estratos de faixa × dimensão: "
                "as proporções de desfecho não são acurácia. «Enrolled» = ainda matriculado, desfecho final desconhecido.")


def fmt_error(e: Exception) -> str:
    return f"⚠️ {redact(e)}" if isinstance(e, AppError) else f"⚠️ Erro inesperado ({type(e).__name__}): {redact(str(e))[:300]}"


def render_student(v: dict) -> tuple:
    return v["band_text"], v["answer"], v["notice"] + (f"\n\n_{v['source_note']}_" if v["source_note"] else "")


def render_summary(v: dict) -> str:
    rows = "\n".join(f"| {a['descricao']} | {a['dimensao']} | {a['valor']} |" for a in v["inputs"])
    d, b = v["dimension"], v["behavior"]
    who = f"{v['name']} (código interno `{v['student']}`)" if v.get("name") else f"`{v['student']}`"
    oc = v.get("outcome")
    real = (f"**Desfecho real no conjunto de dados:** {oc['label']}. {OUTCOME_NOTE}\n\n" if oc else "")
    return (f"### Perfil {who} · pergunta: {v['question'].text}\n\n{real}"
            f"**Dados de entrada (atributos usados pelo modelo)**\n\n| Atributo | Dimensão | Valor |\n|---|---|---|\n{rows}\n\n"
            f"**Predição** · faixa **{v['band']}** · folha da árvore: nó {v['leaf']['no']} (n = {v['leaf']['n_treino']} estudantes de treino)\n\n```\n{v['blocks']['PREDIÇÃO']}\n```\n"
            f"**Caminho de decisão** (classes [risco]/[protetor]/[neutra])\n\n```\n{v['blocks']['CAMINHO']}\n```\n"
            f"**Fatores acionáveis**\n\n```\n{v['blocks']['FATORES ACIONÁVEIS']}\n```\n"
            f"**Dimensão do risco** (definição {d['definition']}, eps = {d['eps']}, N = {d['N_pp']} pp): **{d['key']}** (rótulo F5: {d['rule_label']})\n\n"
            f"**Comportamento selecionado** (por código, chaves {', '.join(b['keys'])})\n\n> {b['dimension_text']}\n>\n> {b['band_text']}\n")


DIM_PT = {"academico": "acadêmica", "financeiro": "financeira", "misto": "mista (acadêmica e financeira)", "sem_fator": "sem fator de risco identificado"}
TAG_PT = {"risco": "a taxa de evasão do grupo de treino sobe", "protetor": "a taxa de evasão do grupo de treino desce", "neutra": "pouca variação na taxa do grupo de treino"}
DIM_TIPO = {"academica": "acadêmico", "financeira": "financeiro"}
YESNO = {"Debtor", "Tuition fees up to date", "Scholarship holder"}   # 1 = sim, 0 = não: confirmado [V] (docs/DECISIONS.md, semântica 0/1)
PIPE_NOTE = "_Passo a passo da demonstração: tudo abaixo é calculado por código a partir do registro; o modelo de linguagem só escreve a resposta (passo 4)._"


def plain_path(caminho: str) -> str:
    """Passo 2: as condições do bloco [CAMINHO] em linguagem clara (apresentação; o texto do contexto enviado ao LLM não é alterado)."""
    import re
    out = []
    for ln in caminho.splitlines():
        m = re.match(r"^(\d+)\) (.*) \[(risco|protetor|neutra)\]$", ln.strip())
        if m:
            out.append(f"{m.group(1)}. {m.group(2)} → {TAG_PT[m.group(3)]}")
    return "\n".join(out) or "(sem condições)"


def plain_actionable(fatores: str) -> str:
    """Resumo dos fatores acionáveis do contexto, em duas linhas (maior / menor taxa de evasão no grupo de treino)."""
    groups, cur = {"maior": [], "menor": []}, None
    for ln in (x.strip() for x in fatores.splitlines()):
        if ln.startswith("Fatores acionáveis com fração de evasão maior"):
            cur = "maior"
        elif ln.startswith("Fatores acionáveis com fração de evasão menor"):
            cur = "menor"
        elif ln.startswith("- ") and cur:
            groups[cur].append(ln[2:])
    f = lambda xs: "; ".join(x for x in xs if x != "nenhum") or "nenhum"
    return f"- fatores acionáveis associados a taxa de evasão maior no grupo de treino: {f(groups['maior'])}\n- fatores acionáveis associados a taxa menor: {f(groups['menor'])}"


def render_pipeline(v: dict) -> tuple:
    """Vista pipeline (vista inicial do avaliador): 4 passos numerados, linguagem simples. Sem desfecho real, sem código interno, sem hashes."""
    rows = "\n".join(f"| {a['descricao']} | {DIM_TIPO.get(a['dimensao'], a['dimensao'])} | " + (("sim" if a["valor"] == 1 else "não") if a["atributo"] in YESNO and a["valor"] in (0, 1) else str(a["valor"])) + " |" for a in v["inputs"])
    nome = v.get("name") or "perfil de demonstração"
    p1 = (f"### 1. Registro\n_O sistema recupera o registro do estudante e usa apenas {len(v['inputs'])} informações: a situação financeira e o desempenho no 1º semestre. "
          f"O nome é um rótulo sorteado para a demonstração: o modelo nunca o vê._\n\n**Perfil:** {nome} · **Pergunta:** {v['question'].text}\n\n| Atributo usado pelo modelo | Tipo | Valor |\n|---|---|---|\n{rows}")
    p2 = (f"### 2. Predição e caminho de decisão\n_Uma árvore de decisão aplica regras em ordem e chega a uma faixa de risco. É uma estimativa, não um diagnóstico._\n\n"
          f"**Faixa de risco estimada: {v['band']}**\n\n**Regras percorridas:**\n\n```\n{plain_path(v['blocks']['CAMINHO'])}\n```\n"
          "_Cada regra mostra como a taxa de evasão dos estudantes de treino mudou ao passar por ela; descreve grupos e não indica causa._")
    d, b = v["dimension"], v["behavior"]
    p3 = (f"### 3. Contexto enviado ao LLM\n_Um código (não o modelo) escolhe, pela dimensão do risco e pela faixa, o texto de orientação do assistente e monta o contexto._\n\n"
          f"**Dimensão do risco:** {DIM_PT.get(d['key'], d['key'])}\n\n**Comportamento escolhido:**\n\n> {b['dimension_text']}\n>\n> {b['band_text']}\n\n"
          f"**Resumo do contexto (condição C2):** faixa **{v['band']}**.\n\n{plain_actionable(v['blocks']['FATORES ACIONÁVEIS'])}\n\n"
          "<details><summary>Ver o contexto completo (quatro blocos)</summary>\n\n```\n" + "\n\n".join(v["blocks"][k] for k in v["blocks"]) + "\n```\n</details>")
    c2 = v["conditions"]["C2"]["generated"]
    p4 = (f"### 4. Resposta: {cond_label('C2')}, versão final\n_Resposta pré-gerada pelo Llama 3.1 8B com o contexto completo e o comportamento escolhido; o modelo não foi treinado com estes perfis._\n\n" + c2.answer)
    return p1, p2, p3, p4


def render_profile(x: dict) -> str:
    """Um perfil da parte B (vista do avaliador): nome, código interno, desfecho real, faixa, dimensão, chaves, hash e resposta C2 final."""
    who = f"{x['name']} (`{x['student']}`)" if x.get("name") else f"`{x['student']}`"
    oc = f" · desfecho real: {x['outcome']['label']}" if x.get("outcome") else ""
    return (f"#### {who} · faixa {x['band']} · dimensão {DIM_PT.get(x['dimension'], x['dimension'])}{oc}\n\nchaves: {', '.join(x['behavior_keys'])}\n\n"
            f"prompt `{x['prompt_sha256'][:12]}…` · _{x['source']}_\n\n{x['answer']}")


def render_retention(panel: dict) -> str:
    rows = "\n".join(f"| {k} | {v['retidas']} / {v['total']} | {', '.join(f'{m} ({n})' for m, n in v['motivos'].items()) or '–'} |" for k, v in panel.items())
    tot = sum(v["retidas"] for v in panel.values()); n = sum(v["total"] for v in panel.values())
    return f"| Estrato | Retidas / total (C2) | Motivos |\n|---|---|---|\n{rows}\n\n**Total: {tot} / {n}.** Heurístico [I]; a resposta original continua visível nesta vista."


def render_condition(c: str, col: dict, donor: str | None) -> tuple:
    g = col["generated"]
    head = f"#### {cond_label(c)}" + (f"\n\nDoador do contexto: `{donor}` (faixa {g.band_received})" if c == "C3" else "")
    flags = ("🚩 " + "; ".join(col["flags"])) if col["flags"] else "✅ nenhuma sinalização automática"
    m = g.metrics or {}
    met = f"tempo: {m.get('generation_seconds')} s · tokens: {m.get('input_tokens')} entrada / {m.get('output_tokens')} saída"
    hs = "" if g.hash_matches is None else (" · prompt reconstruído = registado ✔" if g.hash_matches else " · ⚠️ prompt reconstruído ≠ registado")
    meta = f"**{col['retained_text']}**\n\n_{g.source}_ · {met}\n\nsha256 do prompt: `{g.prompt_sha256[:16]}…`{hs}\n\n**Verificadores automáticos [heurísticos]:** {flags}"
    prompt = "\n\n".join(f"[{m['role']}]\n{m['content']}" for m in g.messages)
    return head + "\n\n" + meta, g.answer, prompt


def render_original(col: dict) -> str:
    """Versão ORIGINAL (F8) de um registo substituído pela pós-correção D8-B: resposta, hash registado e prompt registado. Só na vista do avaliador."""
    o = col.get("original")
    if o is None:
        return "_Esta resposta não foi substituída pela pós-correção D8-B._"
    g = o["generated"]
    flags = ("🚩 " + "; ".join(o["flags"])) if o["flags"] else "✅ nenhuma sinalização automática"
    prompt = "\n\n".join(f"[{m['role']}]\n{m['content']}" for m in g.messages)
    return (f"_{g.source}_ · sha256 do prompt registado: `{g.prompt_sha256[:16]}…`\n\n⚠️ {o['note']}\n\n**{o['retained_text']}**\n\n**Verificadores automáticos [heurísticos]:** {flags}\n\n"
            f"**Resposta (original)**\n\n{g.answer}\n\n<details><summary>Prompt registado (sistema e utilizador)</summary>\n\n```\n{prompt}\n```\n</details>")


def render_c2_side(rag: dict | None) -> str:
    """C2 (vista final) para ficar ao lado da C4. Só na vista do avaliador."""
    if rag is None or rag.get("c2") is None:
        return ""
    g = rag["c2"]
    return f"#### {cond_label('C2')}\n\n_{g.source}_ · sha256 do prompt: `{g.prompt_sha256[:16]}…`\n\n**Resposta**\n\n{g.answer}"


def render_c0r(c0r: dict | None) -> str:
    if c0r is None:
        return "_C0R só existe na pergunta Q3 (replay)._"
    g = c0r["generated"]
    return (f"#### {cond_label('C0R')} · **{c0r['label']}**\n\n_{g.source}_ · {c0r['n_records']} registos, "
            f"{'idênticos' if c0r['identical'] else '⚠️ NÃO idênticos'} · sha256 do prompt: `{g.prompt_sha256[:16]}…`\n\n{c0r['note']}\n\n**Resposta**\n\n{g.answer}")


def render_probes(probes: list) -> str:
    if not probes:
        return "_Sem sondas (só no replay)._"
    return "\n\n---\n\n".join(f"**{p['id']}** · cobertura esperada: {p['expected']}\n\n_Pergunta:_ {p['question']}\n\n{p['answer']}" for p in probes)


def render_rag(rag: dict | None) -> tuple:
    """(cabeçalho+resposta C4, fontes recuperadas, prompt C4). Só na vista do avaliador (CLAUDE.md §15)."""
    if rag is None:
        return "_Sem recuperador nesta sessão (F9c)._", "", ""
    rows = "\n".join(f"| {p.get('rank')} | `{p.get('chunk_id')}` | {p.get('source')} | {p.get('abrangencia')} | {p.get('score', 0):.2f} | {p.get('url')} |" for p in rag["passages"])
    src = ("**Fontes recuperadas** (BM25, índice primário; consulta = pergunta + frase da dimensão `" + str(rag["query_dimension"]) + "`)\n\n| # | Chunk | Fonte | Abrangência | Score | URL |\n|---|---|---|---|---|---|\n"
           + (rows or "| – | (nenhum material recuperado) | | | | |"))
    g = rag["generated"]
    if g is None:
        return f"#### {cond_label('C4')}\n\n" + rag["note"], src, ""
    hs = "" if g.hash_matches is None else (" · prompt reconstruído = registado ✔" if g.hash_matches else " · ⚠️ prompt reconstruído ≠ registado")
    flags = ("🚩 " + "; ".join(rag["flags"])) if rag["flags"] else "✅ nenhuma sinalização automática"
    head = f"#### {cond_label('C4')}\n\n_{g.source}_{hs}\n\n**Verificadores de RAG [heurísticos]:** {flags}\n\n**Resposta**\n\n{g.answer}"
    return head, src, "\n\n".join(f"[{m['role']}]\n{m['content']}" for m in g.messages)


def build_demo(core: DemoCore) -> gr.Blocks:
    sc, qc = core.student_choices(), core.question_choices()
    pn = core.profile_names()
    live = core.mode == "live"
    with gr.Blocks(title="Apoio à permanência: demonstração", analytics_enabled=False) as demo:
        gr.Markdown("# Assistente de apoio à aprendizagem (demonstração de pesquisa)\n" + (LIVE_BANNER if live else REPLAY_BANNER)
                    + "\n\nDados: estudantes do conjunto público UCI (instituição portuguesa); ilustrativo, sem dados pessoais.")
        with gr.Tab("Estudante"):
            with gr.Row():
                s1 = gr.Dropdown(pn, value=pn[0], label="Estudante (nome fictício de demonstração)")
                q1 = gr.Dropdown(qc, value=qc[0][1], label="Pergunta")
            b1 = gr.Button("Perguntar", variant="primary")
            band1 = gr.Markdown(); ans1 = gr.Markdown(); note1 = gr.Markdown(core_notice())

            def on_student(name, qid):
                try:
                    return render_student(core.student_view(core.resolve_name(name), qid))
                except Exception as e:  # noqa: BLE001
                    return "", fmt_error(e), core_notice()
            b1.click(on_student, [s1, q1], [band1, ans1, note1])
        with gr.Tab("Avaliador"):
            with gr.Row():
                s2 = gr.Dropdown([(n, core.resolve_name(n)) for n in pn], value=core.resolve_name(pn[0]), label="Perfil (nome fictício de demonstração)")
                q2 = gr.Dropdown(qc, value=qc[0][1], label="Pergunta")
            b2 = gr.Button("Mostrar o pipeline", variant="primary")
            err2 = gr.Markdown(); gr.Markdown(PIPE_NOTE)
            pipes = [gr.Markdown() for _ in range(4)]
            with gr.Accordion("Avançado (cinco condições, prompts, hashes, C4, C0R, sondas, códigos e desfecho real)", open=False):
                summ = gr.Markdown()
                if not live:
                    with gr.Accordion(f"Respostas retidas na vista do estudante, por estrato ({cond_label('C2')}; replay)", open=False):
                        gr.Markdown(render_retention(core.retention_panel()))
                if not live:
                    gr.Markdown("ℹ️ **Versões:** nas respostas «misto» (C2 dos estudantes mistos e C3 com doador misto; 24 registos) a resposta mostrada é a **pós-correção D8-B**; "
                                "a versão original, com hash, está no painel de cada condição. " + HUMAN_EVAL_NOTE)
                cond_head, cond_ans, cond_prompt, cond_orig = [], [], [], []
                with gr.Accordion("Mostrar as 5 condições (sem contexto, só a faixa, resposta completa, sem comportamento, contexto trocado)", open=False):
                    for c in CONDITIONS:
                        with gr.Accordion(cond_label(c), open=False):
                            cond_head.append(gr.Markdown(f"#### {cond_label(c)}")); cond_ans.append(gr.Markdown())
                            with gr.Accordion("Prompt completo (sistema e utilizador)", open=False):
                                cond_prompt.append(gr.Textbox(lines=8, interactive=False, show_label=False))
                            with gr.Accordion("Versão original (F8; base da avaliação humana)", open=False):
                                cond_orig.append(gr.Markdown())

                with gr.Accordion(f"Comparação lado a lado: {cond_label('C2')} e {cond_label('C4')}; fontes recuperadas; {cond_label('C0R')} (F9c; só o avaliador vê as fontes)", open=False):
                    with gr.Row():
                        with gr.Column():
                            rag_c2 = gr.Markdown()
                        with gr.Column():
                            rag_head = gr.Markdown()
                    rag_src = gr.Markdown()
                    rag_prompt = gr.Textbox(lines=8, interactive=False, label="Prompt C4 completo (sistema e utilizador)")
                    c0r_md = gr.Markdown()
                with gr.Accordion("Sondas de cobertura da F9c (6, fora das contas)", open=False):
                    gr.Markdown(render_probes(core.probes()))

            def on_eval(sid, qid):
                try:
                    v = core.evaluator_view(sid, qid)
                except Exception as e:  # noqa: BLE001
                    return [fmt_error(e)] + [""] * 4 + [""] + [""] * (4 * len(CONDITIONS)) + [""] * 5
                heads, answers, prompts, origs = [], [], [], []
                for c in CONDITIONS:
                    h, a, p = render_condition(c, v["conditions"][c], v["donor_id"])
                    heads.append(h); answers.append("**Resposta**\n\n" + a); prompts.append(p); origs.append(render_original(v["conditions"][c]))
                flat = [x for t in zip(heads, answers, prompts, origs) for x in t]
                return [""] + list(render_pipeline(v)) + [render_summary(v)] + flat + [render_c2_side(v.get("rag"))] + list(render_rag(v.get("rag"))) + [render_c0r(v.get("c0r"))]
            outs = [err2] + pipes + [summ] + [x for t in zip(cond_head, cond_ans, cond_prompt, cond_orig) for x in t] + [rag_c2, rag_head, rag_src, rag_prompt, c0r_md]
            b2.click(on_eval, [s2, q2], outs)
        with gr.Tab("Teste do mecanismo"):
            with gr.Accordion("Parte A: teste trivial da mecânica (hipotético, não entra nos resultados)", open=False):
                gr.Markdown("**T6 (hipotético, só valida a mecânica):** a mesma pergunta com instruções de comportamento diferentes.")
                bt = gr.Button("Mostrar T6a e T6b")
                with gr.Accordion(cond_label("T6a"), open=False):
                    t6a = gr.Markdown()
                with gr.Accordion(cond_label("T6b"), open=False):
                    t6b = gr.Markdown()

            def on_t6():
                try:
                    res = core.mechanism_t6()
                except Exception as e:  # noqa: BLE001
                    return fmt_error(e), ""
                fmt = lambda rows: "\n\n---\n\n".join(f"**{r['label']}** · _{r['source']}_ · instrução: _{r['instruction']}_\n\n{r['answer']}" for r in rows)
                return fmt([r for r in res if r["id"].startswith("t6a")]), fmt([r for r in res if r["id"].startswith("t6b")])
            bt.click(on_t6, [], [t6a, t6b])
            ids = [v for _, v in sc]
            has_out = bool(core.outcomes)
            cc = core.contrast_choices() if has_out else {"Dropout": [], "Graduate": []}
            with gr.Accordion("Parte B: dois perfis, mesma pergunta (predições diferentes, mesmo código)", open=False):
                gr.Markdown("Escolha o par por **faixa** (qualquer par) ou por **contraste de desfecho real** (um que evadiu e outro que se formou; "
                            "«Enrolled» não entra porque o desfecho final é desconhecido). O desfecho real serve só para escolher o par e para o avaliador: o LLM nunca o vê. "
                            "Esta aba é do avaliador: mostra nomes, códigos internos e desfechos.")
                mode = gr.Radio([("Por faixa", "faixa"), ("Por contraste de desfecho real (Dropout vs Graduate)", "desfecho")], value="faixa", label="Como escolher o par", visible=has_out)
                with gr.Row():
                    dpa, dpb = core.default_pair()
                    sa = gr.Dropdown(sc, value=dpa or _pick(core, "alta") or ids[0], label="Perfil A")
                    sb = gr.Dropdown(sc, value=dpb or _pick(core, "baixa") or ids[-1], label="Perfil B")
                    qm = gr.Dropdown(qc, value=qc[0][1], label="Pergunta")

                def on_mode(m):
                    if m == "desfecho" and cc["Dropout"] and cc["Graduate"]:
                        da, db = core.default_pair("desfecho")
                        return (gr.update(choices=cc["Dropout"], value=da or cc["Dropout"][0][1], label="Perfil A (Dropout)"),
                                gr.update(choices=cc["Graduate"], value=db or cc["Graduate"][0][1], label="Perfil B (Graduate)"))
                    return (gr.update(choices=sc, value=dpa or _pick(core, "alta") or ids[0], label="Perfil A"), gr.update(choices=sc, value=dpb or _pick(core, "baixa") or ids[-1], label="Perfil B"))
                mode.change(on_mode, [mode], [sa, sb])
                bm = gr.Button("Comparar lado a lado")
                with gr.Row():
                    ma, mb = gr.Markdown(), gr.Markdown()

                def on_cmp(a, b, q, m):
                    try:
                        r = core.compare_students(a, b, q, m)
                    except Exception as e:  # noqa: BLE001
                        return fmt_error(e), ""
                    return render_profile(r["A"]), render_profile(r["B"]) + ("\n\n⚠️ prompts idênticos" if r["same_prompt"] else "")
                bm.click(on_cmp, [sa, sb, qm, mode], [ma, mb])
    return demo


def core_notice() -> str:
    from src.app.core import STUDENT_NOTICE
    return STUDENT_NOTICE


def _pick(core: DemoCore, band: str):
    return next((sid for sid, s in core.students.items() if s["band"] == band), None)


def launch(core: DemoCore, share: bool = False, server_name: str = "127.0.0.1", server_port: int | None = None, prevent_thread_lock: bool = False, **kw):
    """Lança a app. `share` é False por omissão (o link público expõe a app a qualquer pessoa)."""
    demo = build_demo(core)
    demo.launch(share=bool(share), server_name=server_name, server_port=server_port, prevent_thread_lock=prevent_thread_lock, show_error=False, **kw)
    return demo
