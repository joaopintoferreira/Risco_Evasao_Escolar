"""F8: amostra de 30 estudantes de TREINO estratificada por faixa x dimensão (B1/N10) e doadores do placebo C3. Determinístico (seed 42).

Fundamentação: CLAUDE.md §10 (F8: amostra estratificada por dimensão; C3 = contexto de dimensão oposta); docs/DECISIONS.md §3ad.
Nunca toca no hold-out (usa só `TrainPathProvider`). Exclui os 6 estudantes de `f4_examples` (conjunto de desenvolvimento do prompt).
A lista é gravada em experiments/f8/sample.json ANTES da corrida e nunca é sobrescrita.
"""
import hashlib
import json
import random

import numpy as np

from src.common.config import ROOT
from src.context.build_f4 import FIXED_EXAMPLES
from src.dimension.main import classify_main
from src.explain.path import extract_path, record_id  # noqa: F401
from src.prompting.behaviors import BAND_TO_KEY

BANDS = ("baixa", "media", "alta")
DIMS = ("academico", "financeiro", "misto", "sem_fator")


def stratum_name(band: str, dim: str) -> str:
    return f"{band}|{dim}"


def canonical_sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def allocate(sizes: dict, total: int, min_each: int) -> dict:
    """Mínimo `min_each` por estrato não vazio (ou todos, se houver menos candidatos); resto proporcional ao tamanho (maiores restos), com teto."""
    quota = {k: min(min_each, n) for k, n in sizes.items() if n > 0}
    remaining = total - sum(quota.values())
    while remaining > 0:
        room = {k: sizes[k] - quota[k] for k in quota if sizes[k] - quota[k] > 0}
        if not room:
            break
        w = sum(sizes[k] for k in room)
        ideal = {k: remaining * sizes[k] / w for k in room}
        add = {k: min(int(np.floor(ideal[k])), room[k]) for k in room}
        left = remaining - sum(add.values())
        for k in sorted(room, key=lambda k: (-(ideal[k] - np.floor(ideal[k])), k)):
            if left <= 0:
                break
            if add[k] < room[k]:
                add[k] += 1; left -= 1
        for k, v in add.items():
            quota[k] += v
        new_remaining = total - sum(quota.values())
        if new_remaining == remaining:
            break
        remaining = new_remaining
    return quota


def classify_train(provider, cfg: dict) -> list:
    """Para cada estudante de treino: posição no CSV, folha, faixa e dimensão (B1/N10 congelada). Constante por folha."""
    ft, cat = provider.ft, {f["nome"]: f for f in __import__("src.data.catalog", fromlist=["x"]).load_catalog(cfg)}
    leaves = ft.model.apply(ft.X_train); per_leaf = {}
    for lf in sorted(set(leaves.tolist())):
        sp = extract_path(ft, ft.X_train[int(np.flatnonzero(leaves == lf)[0])], "x", cfg["f3"]["eps"], cfg["bands"]["cuts"])
        per_leaf[lf] = (BAND_TO_KEY[sp.band], classify_main(sp, cat, cfg).key)
    return [{"csv_position": int(ft.train_pos[i]), "leaf": int(leaves[i]), "band": per_leaf[int(leaves[i])][0], "dimension": per_leaf[int(leaves[i])][1]}
            for i in range(len(ft.train_pos))]


def build_sample(provider, cfg: dict) -> dict:
    f8 = cfg["f8"]; seed = f8["seed"]
    dev = {pos for _, pos, _ in FIXED_EXAMPLES}
    rows = classify_train(provider, cfg)
    cand = {}
    for r in rows:
        if r["csv_position"] not in dev:
            cand.setdefault(stratum_name(r["band"], r["dimension"]), []).append(r)
    sizes = {k: len(v) for k, v in cand.items()}
    quota = allocate(sizes, f8["n_students"], f8["min_per_stratum"])
    students, strata = [], {}
    for name in sorted(quota):
        pool = sorted(cand[name], key=lambda r: r["csv_position"])
        picked = random.Random(f"{seed}-sample-{name}").sample(pool, quota[name])
        strata[name] = {"candidates": sizes[name], "quota": quota[name], "selected": len(picked)}
        students += [{**p, "stratum": name} for p in picked]
    for i, s in enumerate(students):
        s["id"] = f"f8_s{i + 1:02d}"
    possible = [stratum_name(b, d) for b in BANDS for d in DIMS]
    empty = [k for k in possible if k not in sizes]
    small = [k for k in quota if min(sizes[k], quota[k]) <= f8["min_per_stratum"]]  # estratos só com a quota mínima (n <= 2): conclusões por estrato impossíveis
    lst = [{k: s[k] for k in ("id", "csv_position", "stratum", "band", "dimension", "leaf")} for s in students]
    return {"version": "f8-sample-1", "seed": seed, "n_students": len(lst), "excluded_dev_positions": sorted(dev), "strata": strata,
            "empty_strata": empty, "small_strata": sorted(small), "shortfalls": sorted(k for k, v in strata.items() if v["selected"] < v["quota"]),
            "students": lst, "students_sha256": canonical_sha(lst)}


def build_donors(sample: dict, seed: int) -> dict:
    """Doador de faixa E dimensão diferentes das do estudante, dentro da própria amostra; nunca o próprio. Determinístico."""
    st = sample["students"]; out = {}
    for s in st:
        pool = sorted(d["id"] for d in st if d["band"] != s["band"] and d["dimension"] != s["dimension"])
        if not pool:
            raise ValueError(f"sem doador possível para {s['id']}")
        out[s["id"]] = random.Random(f"{seed}-donor-{s['id']}").choice(pool)
    return {"version": "f8-donors-1", "seed": seed, "donors": out, "donors_sha256": canonical_sha(out)}


def write_frozen(path, obj, check_sha_key: str) -> bool:
    """Grava uma vez. Se o ficheiro já existe, verifica que é idêntico (nunca sobrescreve); devolve True se escreveu."""
    p = ROOT / path
    if p.exists():
        if json.loads(p.read_text(encoding="utf-8")) != json.loads(json.dumps(obj)):
            raise ValueError(f"{path} já existe e difere do recalculado: a lista está congelada")
        return False
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    return True


def load_frozen(cfg: dict) -> tuple:
    sample = json.loads((ROOT / cfg["f8"]["sample_file"]).read_text(encoding="utf-8"))
    donors = json.loads((ROOT / cfg["f8"]["donors_file"]).read_text(encoding="utf-8"))
    if canonical_sha(sample["students"]) != sample["students_sha256"] or canonical_sha(donors["donors"]) != donors["donors_sha256"]:
        raise ValueError("sample.json ou donors.json alterados: hash não confere")
    return sample, donors


def main():
    from src.common.config import load_config
    from src.service.provider import TrainPathProvider
    cfg = load_config(); prov = TrainPathProvider(cfg)
    sample = build_sample(prov, cfg); donors = build_donors(sample, cfg["f8"]["seed"])
    print("amostra gravada:", write_frozen(cfg["f8"]["sample_file"], sample, "students_sha256"),
          "doadores gravados:", write_frozen(cfg["f8"]["donors_file"], donors, "donors_sha256"))
    print(json.dumps({k: sample[k] for k in ("strata", "empty_strata", "small_strata", "shortfalls", "students_sha256")}, indent=1))


if __name__ == "__main__":
    main()
