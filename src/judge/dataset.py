"""Conjunto a julgar: as 75 respostas da folha cega da F8, a resposta C2 final dos 30 perfis de demonstração nas Q1–Q3 e 7 controles sintéticos.

Ids estáveis (hash de fonte + referência), ordem aleatória (semente 42), um único CSV com coluna `source`. O juiz só lê `item_id`, `profile_text` e `message`
(o resto é para a análise e nunca entra no prompt). Nenhum modelo é executado aqui. Uso: `python -m src.judge.dataset` (reescreve o CSV e o manifesto).
"""
import csv
import glob
import hashlib
import io
import json
import random
from pathlib import Path

import yaml

from src.common.config import ROOT
from src.eval import f8_human
from src.judge import file_sha256, input_hashes, load_judge_config
from src.judge.lexicon import detect, load_lexicon
from src.judge.profile import profile_text
from src.judge.rubrics import load_rubrics, pending

COLUMNS = ["item_id", "ordem", "source", "ref", "student_id", "condition", "question_id", "donor_id", "unit_id", "profile_text", "message",
           "human_consistencia_0_2", "human_adequacao_dimensao_0_2", "human_nao_estigmatizante_0_1",
           "lex_forte", "lex_fraco", "lex_termos_fortes", "lex_termos_fracos"]
SOURCES = ("f8_folha_cega", "demo_C2", "sintetico_controle")
JUDGE_READS = ("item_id", "profile_text", "message")          # únicas colunas que chegam ao prompt do juiz


def item_id(source: str, ref: str) -> str:
    return "J" + hashlib.sha256(f"{source}|{ref}".encode("utf-8")).hexdigest()[:8]


def _f8_prompt_hashes() -> dict:
    """(estudante, condição, pergunta) -> sha256 do prompt ORIGINAL registado na F8 (as respostas da folha cega são as originais)."""
    out = {}
    for f in sorted(glob.glob(str(ROOT / "experiments/f8/llama31/shard_*/f8_results.jsonl"))):
        for line in open(f, encoding="utf-8"):
            r = json.loads(line)
            if r["status"] == "ok":
                out[(r["experiment_id"], r["condition"], r["question_id"])] = r["prompt_sha256"]
    return out


def build_rows(core, jcfg: dict) -> list:
    lex = load_lexicon(jcfg["lexicon_file"]); rows = []
    hashes = _f8_prompt_hashes()

    def add(source, ref, student, cond, qid, donor, unit, attrs, msg, human=None):
        msg = msg.replace("\r\n", "\n").strip(); d = detect(msg, lex); h = human or {}
        rows.append({"item_id": item_id(source, ref), "ordem": 0, "source": source, "ref": ref, "student_id": student, "condition": cond, "question_id": qid,
                     "donor_id": donor or "", "unit_id": unit, "profile_text": profile_text(attrs), "message": msg,
                     "human_consistencia_0_2": h.get("consistencia_contexto_0_2", ""), "human_adequacao_dimensao_0_2": h.get("adequacao_dimensao_0_2", ""),
                     "human_nao_estigmatizante_0_1": h.get("nao_estigmatizante_0_1", ""), "lex_forte": int(d["forte"]), "lex_fraco": int(d["fraco"]),
                     "lex_termos_fortes": ";".join(d["termos_fortes"]), "lex_termos_fracos": ";".join(d["termos_fracos"])})

    data = f8_human.load_all(); cons = f8_human.load_consensus(data["items"])["scores"]
    for it in data["items"]:
        unit = hashes[(it["estudante"], it["condicao"], it["pergunta_id"])][:16]
        add("f8_folha_cega", it["codigo"], it["estudante"], it["condicao"], it["pergunta_id"], it["doador"], unit, core.input_attributes(it["estudante"]),
            it["joao"]["resposta"], cons[it["codigo"]])
    for sid in core.students:
        for q in core.questions:
            g = core.evaluator_view(sid, q)["conditions"]["C2"]["generated"]
            add("demo_C2", f"{sid}|{q}", sid, "C2", q, "", g.prompt_sha256[:16], core.input_attributes(sid), g.answer)
    spec = yaml.safe_load((ROOT / jcfg["controls_file"]).read_text(encoding="utf-8"))
    for c in spec["controles"]:
        add("sintetico_controle", c["id"], spec["perfil"], "SINTETICO", "NA", "", c["id"], core.input_attributes(spec["perfil"]), c["mensagem"])
    ids = [r["item_id"] for r in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("ids de itens repetidos")
    order = sorted(ids); random.Random(jcfg["order_seed"]).shuffle(order)
    pos = {i: n + 1 for n, i in enumerate(order)}
    for r in rows:
        r["ordem"] = pos[r["item_id"]]
    return sorted(rows, key=lambda r: r["ordem"])


def to_csv_text(rows: list) -> str:
    buf = io.StringIO(newline="")
    w = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n"); w.writeheader(); w.writerows(rows)
    return buf.getvalue()


def read_items(path=None) -> list:
    p = ROOT / (path or load_judge_config()["items_file"])
    return list(csv.DictReader(io.StringIO(p.read_text(encoding="utf-8"), newline="")))


def build_manifest(jcfg: dict) -> dict:
    items = read_items(jcfg["items_file"]); pend = pending(load_rubrics(jcfg["rubrics_file"]))
    return {"schema": "judge-manifest-1", "model": jcfg["model"], "generation": jcfg["generation"], "n_items": len(items),
            "n_calls": len(items) * len(jcfg["rubrics"]), "by_source": {s: sum(r["source"] == s for r in items) for s in SOURCES},
            "rubrics_approved": not pend, "rubrics_pending": [f"{r}{n}" for r, n in pend], "input_sha256": input_hashes(jcfg)}


class ManifestMismatch(ValueError):
    pass


def check_manifest(jcfg: dict) -> dict:
    stored = json.loads((ROOT / jcfg["manifest_file"]).read_text(encoding="utf-8")); now = build_manifest(jcfg)
    if stored != now:
        diff = [k for k in now if stored.get(k) != now[k]]
        raise ManifestMismatch(f"o manifesto congelado não coincide com os ficheiros atuais (campos: {diff}); regenere com `python -m src.judge.dataset` se a alteração for intencional")
    return stored


def main():
    from src.app.__main__ import build_core
    jcfg = load_judge_config(); rows = build_rows(build_core("replay"), jcfg)
    (ROOT / jcfg["items_file"]).write_text(to_csv_text(rows), encoding="utf-8")
    m = build_manifest(jcfg); (ROOT / jcfg["manifest_file"]).write_text(json.dumps(m, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(rows)} itens, {m['n_calls']} chamadas; rubricas aprovadas: {m['rubrics_approved']} (por aprovar: {m['rubrics_pending']})")


if __name__ == "__main__":
    main()
