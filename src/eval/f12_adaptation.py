"""F12: exemplos de adaptação para o professor: a MESMA pergunta, perfis de dimensões e faixas diferentes, resposta C2 final, desfecho real, faixa e dimensão.

Fundamentação: Transc. 03:16 (mesma interação, indivíduos diferentes, mostrar a adaptação) e 12:13 (duas, três pessoas por classe); CLAUDE.md §10 (F12); docs/DECISIONS.md §3an.
Os perfis são escolhidos por sorteio com semente fixa (random.Random("42-f12-adapt-<dimensão>")): 3 por dimensão; «misto» só tem 2 perfis na amostra congelada (ambos faixa alta).
Replay: as respostas são as pré-geradas (F8; pós-correção D8-B para os «misto»). O desfecho real vem do conjunto de dados e o LLM nunca o vê.
Gera `reports/f12_adaptacao_exemplos.md`. Uso: `python -m src.eval.f12_adaptation [--question Q1]`.
"""
import argparse
import random
from collections import Counter

from src.common.config import ROOT

REPORT = "reports/f12_adaptacao_exemplos.md"
SEED = 42
DIMS = (("academico", "acadêmica"), ("financeiro", "financeira"), ("misto", "mista"), ("sem_fator", "sem fator de risco"))
BAND_ORDER = {"alta": 0, "media": 1, "baixa": 2}


def pick_profiles(students: list, seed: int = SEED, per_dim: int = 3) -> dict:
    """{dimensão: [ids]}: até `per_dim` por dimensão, por sorteio com semente fixa; mostrados por faixa (alta, média, baixa) e id."""
    out = {}
    for d, _ in DIMS:
        pool = [s for s in students if s["dimension"] == d]
        got = random.Random(f"{seed}-f12-adapt-{d}").sample(pool, min(per_dim, len(pool)))
        out[d] = [s["id"] for s in sorted(got, key=lambda s: (BAND_ORDER[s["band"]], s["id"]))]
    return out


def build_report(core, qid: str = "Q1", seed: int = SEED) -> str:
    q = core.resolve_question(qid)
    picks = pick_profiles(list(core.students.values()), seed)
    n_by_dim = Counter(s["dimension"] for s in core.students.values())
    L = ["# F12: exemplos de adaptação do assistente (mesma pergunta, perfis diferentes)", "",
         f"> Gerado por `python -m src.eval.f12_adaptation --question {qid}`. **Replay:** as respostas são **pré-geradas** (Llama 3.1 8B, temperatura 0; F8; para os perfis «misto», a versão pós-correção D8-B) e "
         "não há conversa em tempo real. Estudantes do conjunto público UCI (instituição portuguesa) com nomes fictícios sorteados; ilustrativo, sem dados pessoais.", "",
         f"**Pergunta (a mesma em todos os exemplos, {qid}):** «{q.text}»", "",
         "## Como ler", "",
         "- A resposta mostrada é a **C2 final**: contexto completo da predição e do caminho de decisão, mais o texto de comportamento escolhido **por código** a partir da dimensão e da faixa "
         "(ver `reports/f12_tabela_comportamentos.md`). O nome do perfil serve só para recuperar o registo e **não entra no prompt**.",
         "- **O LLM nunca vê o desfecho real.** Só recebe a predição (faixa) e o contexto. O desfecho real (coluna `Target` do conjunto de dados) aparece aqui só para quem avalia. "
         "«Enrolled» = ainda matriculado, desfecho final desconhecido (nas contas do modelo é tratado como «não evadiu»).",
         "- **A amostra de 30 perfis foi escolhida por estratos de faixa × dimensão, não ao acaso.** As proporções de desfecho dos exemplos e do apêndice **não são acurácia** do modelo; "
         "a avaliação do classificador está em `reports/f2_holdout_report.md` (hold-out aberto uma única vez, AUC 0,881).",
         "- Faixa e desfecho real podem divergir (por exemplo, um perfil de faixa alta que não evadiu): a faixa é uma estimativa do modelo, não um diagnóstico.",
         f"- **Escolha dos perfis:** 3 por dimensão, por sorteio com semente fixa ({seed}); «misto» só tem **{n_by_dim['misto']} perfis** na amostra congelada, ambos de faixa alta. "
         "Não se alterou a amostra: com B1/N = 10 pp, `misto` só ocorre em faixa alta (DECISIONS §3p). **Limitação:** não há exemplo de «misto» em faixa média ou baixa.",
         "- Respostas que a vista do estudante reteria por regra (D9: percentual, termo protegido, título, termo interno) vêm assinaladas; aqui mostra-se a resposta completa.", ""]
    same = {}
    for d, _ in DIMS:
        for sid in picks[d]:
            same.setdefault(core.generate(sid, q, "C2").prompt_sha256, []).append(core.name_of[sid])
    groups = [v for v in same.values() if len(v) > 1]
    if groups:
        L += ["- **Perfis com prompt idêntico:** " + "; ".join(" = ".join(v) for v in groups) + ". O contexto vem do **caminho de decisão** (folha da árvore), não dos valores individuais: "
              "perfis na mesma folha, com a mesma faixa e dimensão, recebem o mesmo prompt e, com temperatura 0, a mesma resposta.", ""]
    for d, label in DIMS:
        L += [f"## Dimensão {label} ({len(picks[d])} perfis)", ""]
        for sid in picks[d]:
            st = core.students[sid]; g = core.generate(sid, q, "C2"); oc = core.outcome(sid)
            prep, _, _ = core.prepare(sid, q, "C2"); held = core.student_view(sid, qid)["held"]
            L += [f"### {core.name_of[sid]} (código interno `{sid}`)", "",
                  f"- **Faixa estimada:** {st['band'].replace('media', 'média')} · **Dimensão (B1):** {label} · estrato `{st['stratum']}`",
                  f"- **Desfecho real no conjunto de dados:** {oc['label']}",
                  f"- **Chaves de comportamento:** {', '.join(prep.behavior.keys)}",
                  f"- **Versão da resposta:** {g.source} · prompt `{g.prompt_sha256[:12]}…`" + (" · ⚠️ a vista do estudante reteria esta resposta (D9)" if held else ""), "",
                  "**Resposta C2 (final):**", ""] + ["> " + ln if ln.strip() else ">" for ln in g.answer.strip().splitlines()] + [""]
    L += ["## Apêndice: os 30 perfis", "", "| Nome | Código | Faixa | Dimensão (B1) | Estrato | Desfecho real |", "|---|---|---|---|---|---|"]
    for sid, st in core.students.items():
        L.append(f"| {core.name_of[sid]} | `{sid}` | {st['band'].replace('media', 'média')} | {dict(DIMS)[st['dimension']]} | `{st['stratum']}` | {core.outcome(sid)['label']} |")
    cnt = Counter((s["stratum"], core.outcomes[i]) for i, s in core.students.items())
    L += ["", "### Desfecho real por estrato (contagens, não acurácia)", "", "| Estrato | Dropout | Graduate | Enrolled (desfecho final desconhecido) |", "|---|---|---|---|"]
    for stt in sorted({s["stratum"] for s in core.students.values()}):
        L.append(f"| `{stt}` | {cnt[(stt, 'Dropout')]} | {cnt[(stt, 'Graduate')]} | {cnt[(stt, 'Enrolled')]} |")
    tot = Counter(core.outcomes.values())
    L += [f"| **Total** | **{tot['Dropout']}** | **{tot['Graduate']}** | **{tot['Enrolled']}** |", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--question", default="Q1", choices=("Q1", "Q2", "Q3"))
    a = ap.parse_args()
    from src.app.__main__ import build_core
    (ROOT / REPORT).write_text(build_report(build_core("replay"), a.question), encoding="utf-8")
    print("escrito", REPORT)


if __name__ == "__main__":
    main()
