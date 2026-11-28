"""F7: sumário de débito a partir do log e estimativa [I] do tempo da F8. Não extrapola o teste de fumaça do autor.

Fundamentação: CLAUDE.md §10 (F7: medir débito antes de fixar a amostra da F8); docs/DECISIONS.md §3z.
"""
from statistics import mean

F8_CONDITIONS = ("C0", "C1", "C2", "C2b", "C3")


def summarize(records: list) -> dict:
    """Por condição: n, tempos, tokens e memória. Só registos 'ok' com métricas medidas (backend real)."""
    out = {}
    for cond in sorted({r["condition"] for r in records}):
        rs = [r for r in records if r["condition"] == cond and r["status"] == "ok" and r.get("generation_seconds") is not None]
        if not rs:
            continue
        secs = [r["generation_seconds"] for r in rs]
        out[cond] = {"n": len(rs), "mean_seconds": mean(secs), "min_seconds": min(secs), "max_seconds": max(secs),
                     "mean_input_tokens": mean(r["input_tokens"] for r in rs), "mean_output_tokens": mean(r["output_tokens"] for r in rs),
                     "mean_tokens_per_second": mean(r["tokens_per_second"] for r in rs if r.get("tokens_per_second")),
                     "max_gpu_peak_mem_mb": max((r["gpu_peak_mem_mb"] for r in rs if r.get("gpu_peak_mem_mb") is not None), default=None),
                     "hit_max_new_tokens": sum(bool(r.get("hit_max_new_tokens")) for r in rs)}
    return out


def estimate_f8(summary: dict, n_students: int, n_questions: int = 3) -> dict | None:
    """[I] Tempo de GERAÇÃO da F8 = estudantes x perguntas x (C0+C1+C2+C2b+C3). C3 usa a média de C2 (mesmo tamanho de contexto, hipótese).
    Exclui carregamento do modelo, instalação, montagem de prompts, I/O do Drive e repetições. Devolve None se faltar alguma condição."""
    per = {c: summary[c]["mean_seconds"] for c in ("C0", "C1", "C2", "C2b") if c in summary}
    if len(per) < 4:
        return None
    per["C3"] = per["C2"]
    total = n_students * n_questions * sum(per.values())
    return {"n_students": n_students, "n_questions": n_questions, "generations": n_students * n_questions * len(F8_CONDITIONS),
            "seconds": total, "hours": total / 3600, "per_condition_mean_seconds": per}


def report_md(summary: dict, sample_sizes=(30, 60, 120)) -> str:
    L = ["# F7: débito (gerado a partir do log)", "",
         "Medido na sessão do autor (Colab/GPU). 6 estudantes x 1 pergunta por condição: amostra pequena, **sem inferência estatística**. "
         "O tempo exclui carregamento do modelo, instalação e montagem de prompts.", "",
         "| condição | n | s (média) | s (mín–máx) | tokens in | tokens out | tok/s | pico GPU (MB) | atingiu max_new_tokens |", "|---|---|---|---|---|---|---|---|---|"]
    for c, s in summary.items():
        L.append(f"| {c} | {s['n']} | {s['mean_seconds']:.1f} | {s['min_seconds']:.1f}–{s['max_seconds']:.1f} | {s['mean_input_tokens']:.0f} | "
                 f"{s['mean_output_tokens']:.0f} | {s['mean_tokens_per_second']:.1f} | {s['max_gpu_peak_mem_mb']} | {s['hit_max_new_tokens']} |")
    L += ["", "## Estimativa [I] do tempo de geração da F8", "",
          "Hipóteses: 3 perguntas; 5 condições (C0, C1, C2, C2b, C3); C3 com o tempo médio de C2; tempos médios da F7 aplicáveis à amostra da F8; "
          "sem repetições; sem recarregar o modelo; sessão sem desconexões. A variação por estudante e a de comprimento de saída não estão modeladas.", "",
          "| estudantes | gerações | horas (geração) |", "|---|---|---|"]
    for n in sample_sizes:
        e = estimate_f8(summary, n)
        L.append(f"| {n} | {e['generations']} | {e['hours']:.2f} |" if e else f"| {n} | n/d | n/d |")
    return "\n".join(L) + "\n"
