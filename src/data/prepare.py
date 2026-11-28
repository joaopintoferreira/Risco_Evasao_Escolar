"""F1: valida os dados, grava split/manifesto e o perfil dos dados. Uso: `python -m src.data.prepare`.

Fundamentação: CLAUDE.md §10 (F1), §11. O perfil NÃO relaciona atributos com o alvo e não usa o hold-out
para nenhuma decisão: só conta classes por partição para verificar a estratificação.
"""
import hashlib
import json

import numpy as np
import pandas as pd

from src.common.config import ROOT, load_config, set_seed, verify_csv_hash
from src.data.catalog import load_catalog, select_columns
from src.data.loader import binary_target, load_raw
from src.data.split import make_split, save_split


def _binary_columns(df: pd.DataFrame, target: str) -> list[str]:
    return [c for c in df.columns if c != target and set(df[c].unique()) <= {0, 1}]


def build_profile(df: pd.DataFrame, cfg: dict, split: dict, catalog: list[dict]) -> str:
    t = cfg["data"]["target_column"]
    y = binary_target(df, cfg)
    cat = {f["nome"]: f for f in catalog}
    bins = _binary_columns(df, t)
    L = ["# Perfil dos dados (F1)", "",
         "Gerado por `python -m src.data.prepare`. Sem resultados de modelos; sem relação atributo-alvo; "
         "o hold-out só entra na contagem de classes (verificação de estratificação).", "",
         "## Dimensões e qualidade [V]", "",
         f"- Linhas × colunas: {df.shape[0]} × {df.shape[1]} (36 atributos + `{t}`)",
         f"- Valores ausentes: {int(df.isna().sum().sum())}",
         f"- Linhas duplicadas: {int(df.duplicated().sum())}",
         f"- Tipos: {', '.join(f'{k}: {v}' for k, v in df.drop(columns=t).dtypes.astype(str).value_counts().items())} (atributos); `{t}`: {df[t].dtype}",
         "- Transformação aplicada: `strip()` nos nomes das colunas. Valores inalterados.", "",
         "## Classes por partição [V]", "",
         "| Partição | n | Graduate | Dropout | Enrolled | % Dropout |", "|---|---|---|---|---|---|"]
    for name, ix in [("Total", np.arange(len(df))), ("Treino", split["train"]), ("Hold-out", split["test"])]:
        s = df.iloc[ix]; c = s[t].value_counts()
        L.append(f"| {name} | {len(s)} | {c.get('Graduate',0)} | {c.get('Dropout',0)} | {c.get('Enrolled',0)} | {100*(s[t]=='Dropout').mean():.2f} |")
    L += ["", "## Validação cruzada (treino) [V]", "", "| Fold | n treino | n validação | % Dropout (val) |", "|---|---|---|---|"]
    for f in split["folds"]:
        L.append(f"| {f['fold']} | {len(f['train'])} | {len(f['val'])} | {100*y.iloc[f['val']].mean():.2f} |")
    L += ["", "## Cenários × conjuntos (número de atributos) [V]", "", "| Cenário | M0 | M1 | M2 |", "|---|---|---|---|"]
    for sc in ("S1", "S2", "S3"):
        L.append(f"| {sc} | " + " | ".join(str(len(select_columns(catalog, sc, m))) for m in ("M0", "M1", "M2")) + " |")
    L += ["", "S1 com M2 tem apenas os atributos financeiros (ver DECISIONS.md, D1/D5).", "",
          "## Colunas binárias (valores {0,1}) [V]", "",
          "Detetadas empiricamente. Semântica 0/1 confirmada [V] pelo utilizador no artigo da base (Realinho et al., Data 7(11):146, 2022, apêndice A8–A10).", "",
          "| Coluna | Codificação 0/1 | Protegida | Entra no contexto |", "|---|---|---|---|"]
    for c in bins:
        f = cat[c]
        L.append(f"| {c} | {f['codificacao_01']} | {'sim' if f['protegido'] else 'não'} | {'sim' if f['entra_no_contexto'] else 'não'} |")
    L += ["", "## Intervalos dos atributos numéricos não binários [V]", "", "| Coluna | mín | máx |", "|---|---|---|"]
    for c in df.columns:
        if c != t and c not in bins:
            L.append(f"| {c} | {df[c].min():g} | {df[c].max():g} |")
    p, e, ev = ("Curricular units 1st sem (approved)", "Curricular units 1st sem (enrolled)", "Curricular units 1st sem (evaluations)")
    L += ["", "## Verificações de consistência (informativas, nada foi removido) [I]", "",
          f"- Linhas com unidades aprovadas > inscritas (1º sem.): {int((df[p] > df[e]).sum())}",
          f"- Linhas com unidades aprovadas > avaliações (1º sem.): {int((df[p] > df[ev]).sum())}",
          "- A interpretação destas contagens depende do dicionário UCI e não foi verificada."]
    return "\n".join(L) + "\n"


def main() -> None:
    cfg = load_config()
    set_seed(cfg["seed"])
    sha = verify_csv_hash(cfg)
    df = load_raw(cfg)
    catalog = load_catalog(cfg)
    split = make_split(df, cfg)
    save_split(split, cfg, sha)
    sp = ROOT / cfg["paths"]["split_file"]
    manifest = {
        "csv_sha256": sha,
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "transformations": ["strip() nos nomes das colunas"],
        "class_counts": {k: int(v) for k, v in df[cfg["data"]["target_column"]].value_counts().items()},
        "split_file": cfg["paths"]["split_file"],
        "split_file_sha256": hashlib.sha256(sp.read_bytes()).hexdigest(),
        "n_train": len(split["train"]),
        "n_test": len(split["test"]),
        "seed": cfg["seed"],
    }
    (ROOT / cfg["paths"]["manifest_file"]).write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    (ROOT / cfg["paths"]["reports_dir"] / "f1_data_profile.md").write_text(build_profile(df, cfg, split, catalog), encoding="utf-8")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
