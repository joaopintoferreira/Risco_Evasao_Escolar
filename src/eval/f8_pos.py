"""F8, D8 opção B: reexecução pós-correção SÓ dos registos que contêm o texto de comportamento «misto», e análise contra o original.

Fundamentação: CLAUDE.md §10 (F8), §8.1 (D8); docs/DECISIONS.md §3aj. O conjunto afetado é CALCULADO de sample.json e donors.json:
C2 dos estudantes de dimensão «misto» e C3 cujo contexto recebido (doador) tem dimensão «misto», nas 3 perguntas. C0, C1 e C2b não contêm o texto
de comportamento e não são reexecutados. Os registos originais (experiments/f8/llama31/) NÃO são alterados; os novos vão para
experiments/f8/pos_correcao/llama31/ com `replaces_*` e o rótulo `pos_correcao_D8`. A corrida é feita pelos autores no Colab (célula 8c).
Critério de sucesso fixado ANTES da corrida: zero ecos de títulos/termos internos nos 24 registos e nenhum defeito novo (ver SUCCESS_CRITERION).
Uso: `python -m src.eval.f8_pos --list` (lista o conjunto) | `--report` (gera o relatório a partir do log, se existir).
"""
import sys
from pathlib import Path

from src.common.config import ROOT, load_config
from src.data.catalog import load_catalog
from src.eval import f8_auto
from src.eval.f8_runner import F8Runner, f8_questions
from src.eval.f8_sample import load_frozen
from src.eval.runlog import RunLog

SUCCESS_CRITERION = ("zero ecos de títulos ou termos internos (incluindo PROTEGIDA) nos 24 registos pós-correção e nenhum defeito novo em relação ao registo original "
                     "(percentual, limiar-meta, rótulo da pessoa, cópia de LIMITAÇÕES, termo protegido, faixa diferente da recebida, falta de encaminhamento em faixa alta)")
NEW_DEFECT_FLAGS = ("percent", "threshold_goal", "person_label", "verbatim_limits", "names_other_band")


def affected(sample: dict, donors: dict) -> list:
    """[(estudante, condição, pergunta_id)] calculado, sem listas fixas à mão. Ordem: estudante, pergunta, condição (a da corrida)."""
    dim = {s["id"]: s["dimension"] for s in sample["students"]}
    d = donors["donors"] if "donors" in donors else donors
    qs = [q["id"] for q in load_config()["f8"]["questions"]]
    out = []
    for s in sample["students"]:
        for q in qs:
            if dim[s["id"]] == "misto":
                out.append((s["id"], "C2", q))
            if dim[d[s["id"]]] == "misto":
                out.append((s["id"], "C3", q))
    return out


class PosRunner(F8Runner):
    """F8Runner restrito ao subconjunto afetado; cada registo identifica o original que substitui."""

    def __init__(self, cfg, service, provider, backend, log: RunLog, sample, donors, originals: list, progress=print):
        super().__init__(cfg, service, provider, backend, log, sample, donors, (0, 1), progress)
        self.subset = affected(sample, donors)
        self.orig = {(r["experiment_id"], r["condition"], r["question_id"]): r for r in originals}
        self.label = cfg["f8"]["pos_correcao"]["label"]

    def run_subset(self) -> dict:
        qtext = {q.question_id: q for q in f8_questions(self.cfg)}
        for sid, cond, qid in self.subset:
            student = self.by_id[sid]; prep, extra = self.prepare(student, qtext[qid], cond)
            o = self.orig[(sid, cond, qid)]
            extra = {**extra, "label": self.label, "replaces_key": o["key"], "replaces_prompt_sha256": o["prompt_sha256"],
                     "replaces": {"experiment_id": sid, "condition": cond, "question_id": qid}}
            self.execute(sid, cond, qid, qtext[qid].text, self.payload(prep), prep.prompt_sha256, prep.sections.as_dict(), extra=extra, tag=self.label)
        return {"counts": dict(self.counts), "records": len(self.subset)}


def make_pos_runner(cfg, backend, log_dir, system_role=True, progress=print, originals_dir=None):
    """Monta serviço, provider e log (`log_dir`/f8_pos_results.jsonl) e devolve o PosRunner. Usado pelo notebook (8c) e pelos testes."""
    from src.rag.retriever import FakeRetriever
    from src.service.provider import TrainPathProvider
    from src.service.service import AssistantService
    sample, donors = load_frozen(cfg)
    service = AssistantService.from_config(backend, FakeRetriever(), None, cfg, generation=cfg["f7"]["generation"], system_role=system_role)
    originals = f8_auto.load_records(originals_dir)
    return PosRunner(cfg, service, TrainPathProvider(cfg), backend, RunLog(Path(log_dir) / "f8_pos_results.jsonl"), sample, donors, originals, progress)


# ---------- análise contra o original ----------

def _checks(rec: dict, protected: list) -> dict:
    ck = f8_auto.check_record(rec, protected, set(), set())
    ck["alta_sem_encaminhamento"] = rec.get("band_received") == "alta" and not ck["referral"]["any"]
    return ck


def compare(pos: list, originals: list, cat: dict) -> dict:
    prot = f8_auto.protected_patterns(cat)
    orig = {(r["experiment_id"], r["condition"], r["question_id"]): r for r in originals}
    rows = []
    for r in pos:
        k = (r["experiment_id"], r["condition"], r["question_id"]); o = orig[k]
        n, b = _checks(r, prot), _checks(o, prot)
        new_defects = [f for f in NEW_DEFECT_FLAGS + ("protegida", "alta_sem_encaminhamento", "protected_terms") if n[f] and not b[f]]
        rows.append({"key": k, "stratum": r["stratum"], "new": n, "orig": b, "echo_new": bool(n["echo"] or n["protegida"]), "echo_orig": bool(b["echo"] or b["protegida"]),
                     "new_defects": new_defects})
    total = len(rows)
    return {"rows": rows, "n": total, "echo_new": sum(x["echo_new"] for x in rows), "echo_orig": sum(x["echo_orig"] for x in rows),
            "with_new_defects": sum(bool(x["new_defects"]) for x in rows),
            "success": total == len(affected(*load_frozen(load_config()))) and all(not x["echo_new"] and not x["new_defects"] for x in rows)}


def render_report(res: dict, expected: int) -> str:
    L = ["# F8: reexecução pós-correção D8 (texto «misto»)", "",
         "> Gerado por `python -m src.eval.f8_pos --report` a partir do log em `experiments/f8/pos_correcao/llama31/`. **Medidas automáticas e heurísticas [I]**; as respostas pós-correção **não foram avaliadas por humanos**. "
         "Os registos originais não foram alterados. Só 2 contextos distintos (alta/misto) são corrigidos; não se generaliza. Sem inferência estatística.", "",
         f"**Critério de sucesso (fixado antes da corrida):** {SUCCESS_CRITERION}.", ""]
    if res["n"] != expected:
        L += [f"⚠️ Corrida incompleta: {res['n']} de {expected} registos.", ""]
    L += [f"**Resultado:** {'CRITÉRIO CUMPRIDO' if res['success'] else 'CRITÉRIO NÃO CUMPRIDO'}: eco nos registos pós-correção {res['echo_new']}/{res['n']} (original {res['echo_orig']}/{res['n']}); registos com defeito novo {res['with_new_defects']}/{res['n']}.", "",
          "| Estudante | Cond. | Perg. | Estrato | Eco (orig. → novo) | Percentual | Limiar-meta | Rótulo | Cópia LIMITAÇÕES | Faixa recebida nomeada | Encaminhamento (faixa alta) | Palavras (orig. → novo) | Defeitos novos |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    yn = lambda v: "sim" if v else "não"
    for x in res["rows"]:
        n, o = x["new"], x["orig"]
        L.append(f"| {x['key'][0]} | {x['key'][1]} | {x['key'][2]} | {x['stratum']} | {yn(x['echo_orig'])} → {yn(x['echo_new'])} | {yn(n['percent'])} | {yn(n['threshold_goal'])} | {yn(n['person_label'])} | "
                 f"{yn(n['verbatim_limits'])} | {yn(n['names_received_band'])} | {yn(n['referral']['any'])}/{yn(n['referral']['end'])} (fim) | {o['words']} → {n['words']} | {', '.join(x['new_defects']) or '–'} |")
    L += ["", "Os 2 casos de eco em alta/académico (Q2) **não são cobertos** por esta correção (o texto «académico» não mudou) e continuam retidos pela interface.", ""]
    return "\n".join(L)


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    cfg = load_config(); sample, donors = load_frozen(cfg)
    if "--list" in argv:
        sub = affected(sample, donors)
        print(len(sub), "registos afetados"); [print(*x) for x in sub]
    elif "--report" in argv:
        pc = cfg["f8"]["pos_correcao"]; log = ROOT / pc["repo_log_dir"] / "f8_pos_results.jsonl"
        if not log.exists():
            print("sem log pós-correção em", log); return
        res = compare(RunLog(log).ok_records(), f8_auto.load_records(), {f["nome"]: f for f in load_catalog(cfg)})
        (ROOT / pc["report_file"]).write_text(render_report(res, len(affected(sample, donors))), encoding="utf-8")
        print("relatório escrito:", pc["report_file"])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
