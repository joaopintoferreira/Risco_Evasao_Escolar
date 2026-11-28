"""F11/F12: nomes fictícios e desfecho real dos 30 perfis de demonstração.

Fundamentação: Transc. 12:45–14:37 (dar um nome ao registo; o nome só serve para recuperar o registo); CLAUDE.md §7.6, §15; docs/DECISIONS.md §3an.
- Os nomes são sorteados com semente fixa a partir de uma lista pequena, SEM usar o sexo do registo nem qualquer atributo protegido (este módulo nem lê as colunas do CSV
  nos nomes). O nome é um rótulo de interface: NUNCA entra no prompt e não prova nada sobre a pessoa (nomes têm conotação de sexo; o sorteio é independente do registo).
- O desfecho real (coluna `Target`: Dropout, Graduate, Enrolled) vem do CSV, só para registos de TREINO, e só se mostra na vista do avaliador e nos relatórios.
  O LLM nunca o vê. Enrolled = «ainda matriculado (desfecho final desconhecido)».
"""
import json
import random

from src.common.config import ROOT
from src.eval.f8_sample import canonical_sha

NAMES_FILE = "data/demo/profile_names.json"
SEED = 42
NAME_POOL = ["Ana", "Beatriz", "Camila", "Carla", "Daniela", "Eduarda", "Fernanda", "Gabriela", "Helena", "Isabela", "Juliana", "Larissa", "Letícia", "Mariana",
             "Natália", "Patrícia", "Rafaela", "Tatiane",
             "Bruno", "Carlos", "Diego", "Eduardo", "Felipe", "Fábio", "Gustavo", "Henrique", "Igor", "Leonardo", "Lucas", "Marcelo", "Mateus", "Pedro", "Rafael",
             "Rodrigo", "Thiago", "Vinícius"]
OUTCOME_LABEL = {"Dropout": "evadiu (Dropout)", "Graduate": "formou-se (Graduate)", "Enrolled": "ainda matriculado (desfecho final desconhecido)"}
OUTCOMES = tuple(OUTCOME_LABEL)


def assign_names(students: list, seed: int = SEED, pool: list | None = None) -> dict:
    """Sorteia `len(students)` nomes distintos da lista (random.Random(f"{seed}-f12-names")) e atribui-os por ordem dos ids. Só usa os ids: nenhum atributo do registo."""
    pool = list(pool or NAME_POOL)
    ids = [s["id"] for s in students]
    if len(set(pool)) != len(pool) or len(pool) < len(ids):
        raise ValueError("lista de nomes inválida")
    picked = random.Random(f"{seed}-f12-names").sample(pool, len(ids))
    return {"seed": seed, "method": f'random.Random("{seed}-f12-names").sample(pool, {len(ids)}); atribuição pela ordem dos ids da amostra; nenhum atributo do registo é usado',
            "pool": pool, "unused": [n for n in pool if n not in picked], "students_sha256": canonical_sha(students),
            "assignment": [{"name": n, "id": i} for n, i in zip(picked, ids)]}


def write_names(students: list, path=None) -> dict:
    path = ROOT / (path or NAMES_FILE)
    data = assign_names(students)
    if path.exists():
        if json.loads(path.read_text(encoding="utf-8")) != data:
            raise ValueError(f"{path} já existe e difere do sorteio determinístico: não é sobrescrito")
        return data
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return data


def load_names(students: list, path=None) -> dict:
    """{nome: id}. Valida que o ficheiro versionado corresponde à amostra congelada e ao sorteio determinístico."""
    d = json.loads((ROOT / (path or NAMES_FILE)).read_text(encoding="utf-8"))
    if d != assign_names(students, d["seed"], d["pool"]) or d["students_sha256"] != canonical_sha(students):
        raise ValueError("profile_names.json não corresponde à amostra congelada ou ao sorteio determinístico")
    return {a["name"]: a["id"] for a in d["assignment"]}


def load_outcomes(cfg: dict, students: list, train_positions) -> dict:
    """{id: 'Dropout'|'Graduate'|'Enrolled'} lido da coluna Target SÓ nas posições de treino dos perfis (recusa qualquer posição fora do treino)."""
    from src.data.loader import load_raw
    train = {int(p) for p in train_positions}
    if any(int(s["csv_position"]) not in train for s in students):
        raise ValueError("perfil fora do conjunto de treino: o desfecho do hold-out não é acessível")
    target = load_raw(cfg)[cfg["data"]["target_column"]]
    out = {s["id"]: str(target.iloc[int(s["csv_position"])]) for s in students}
    if set(out.values()) - set(OUTCOMES):
        raise ValueError("desfecho desconhecido no CSV")
    return out


if __name__ == "__main__":
    from src.common.config import load_config
    from src.eval.f8_sample import load_frozen
    sample, _ = load_frozen(load_config())
    d = write_names(sample["students"])
    print(*[f"{a['name']} -> {a['id']}" for a in d["assignment"]], sep="\n")
