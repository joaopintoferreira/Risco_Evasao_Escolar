"""Perfil do estudante em linguagem natural para o juiz: SÓ os 9 atributos acionáveis e os seus valores. Sem faixa, caminho, dimensão, nome, desfecho, condição nem versão."""
YESNO = {"Debtor", "Tuition fees up to date", "Scholarship holder"}   # 1 = sim, 0 = não (confirmado nos autores; docs/DECISIONS.md, semântica 0/1)


def _fmt(v) -> str:
    f = float(v)
    return str(int(f)) if f == int(f) else f"{f:.2f}".rstrip("0").rstrip(".")


def profile_text(attrs: list) -> str:
    """`attrs`: lista de {'atributo','descricao','valor'} (DemoCore.input_attributes)."""
    lines = []
    for a in attrs:
        v = ("sim" if a["valor"] == 1 else "não") if a["atributo"] in YESNO and a["valor"] in (0, 1) else _fmt(a["valor"])
        lines.append(f"- {a['descricao']}: {v}")
    return "Dados do estudante (início do curso e primeiro semestre):\n" + "\n".join(lines)
