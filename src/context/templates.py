"""F4: verbalização determinística de condições (sem LLM).

Fundamentação: Transc. T3 (representação semântica do caminho); Art. §4.5; CLAUDE.md §9.5 e DECISIONS.md §3j.
Regras: flags [V] usam só o significado confirmado; atributos [?]/[I] recebem texto literal e neutro (sem inventar significado,
escala, causalidade ou recomendação); atributos protegidos NUNCA são verbalizados.
"""
import math


class ProtectedAttributeError(ValueError):
    pass


def fmt_num(x: float) -> str:
    """Número com 2 casas e vírgula decimal (determinístico)."""
    return f"{x:.2f}".replace(".", ",")


def count_condition(op: str, threshold: float) -> str:
    """Limiar fracionário de contagem inteira: '<= 4,5' -> 'até 4'; '> 4,5' -> '5 ou mais'."""
    if abs(threshold - math.floor(threshold) - 0.5) > 1e-9:
        raise ValueError(f"Limiar {threshold} não é do tipo x,5; conversão de contagem indevida")
    n = math.floor(threshold)
    return f"até {n}" if op == "<=" else f"{n + 1} ou mais"


def grade_condition(op: str, threshold: float) -> str:
    """Notas com escala [?]: só o número do limiar, sem dizer que é alta ou baixa."""
    return f"até {fmt_num(threshold)}" if op == "<=" else f"acima de {fmt_num(threshold)}"


def _count_bounds(lower, upper):
    """Limites inteiros de uma contagem a partir de limiares x,5: (lower, upper] -> [a, b]."""
    for v in (lower, upper):
        if v is not None and abs(v - math.floor(v) - 0.5) > 1e-9:
            raise ValueError(f"Limiar {v} não é do tipo x,5; conversão de contagem indevida")
    a = None if lower is None else math.floor(lower) + 1
    b = None if upper is None else math.floor(upper)
    if a is not None and b is not None and a > b:
        raise ValueError("intervalo vazio: condições incompatíveis no mesmo caminho")
    return a, b


def interval_text(entry: dict, lower, upper) -> str:
    """Interseção das condições de uma variável: 'rótulo: até 2' / 'exatamente 5' / 'entre 3 e 4' / 'acima de X e até Y'."""
    tpl = entry["template_verbalizacao"]
    label, kind = tpl["rotulo"], tpl["tipo"]
    if kind == "contagem":
        a, b = _count_bounds(lower, upper)
        if a is not None and b is not None:
            txt = f"exatamente {a}" if a == b else f"entre {a} e {b}"
        else:
            txt = f"até {b}" if b is not None else f"{a} ou mais"
    elif kind == "nota":
        if lower is not None and upper is not None:
            txt = f"acima de {fmt_num(lower)} e até {fmt_num(upper)}"
        else:
            txt = grade_condition("<=", upper) if upper is not None else grade_condition(">", lower)
    else:  # binario_sim_nao: uma só condição possível por caminho
        if (lower is None) == (upper is None):
            raise ValueError("flag binária com condições incompatíveis")
        txt = "não" if upper is not None else "sim"
    return f"{label}: {txt}"


def is_zero_count(entry: dict, lower, upper) -> bool:
    """Contagem cujo valor possível é exatamente 0 (limite superior 0): não entra no bloco de fatores acionáveis."""
    tpl = entry["template_verbalizacao"]
    return bool(tpl) and tpl["tipo"] == "contagem" and upper is not None and _count_bounds(lower, upper)[1] == 0


def reading_note(entry: dict, op: str, threshold: float, klass: str):
    """Nota de leitura: só para contagens e só quando a condição percorrida é 'até 0'."""
    tpl = entry["template_verbalizacao"]
    if tpl and tpl["tipo"] == "contagem" and entry.get("nota_de_leitura") and op == "<=" and math.floor(threshold) == 0:
        return entry["nota_de_leitura"][klass]
    return None


def _coding_labels(coding: str) -> dict:
    # "1 = sim; 0 = não" -> {1: "sim", 0: "não"}
    return {int(k.strip()): v.strip() for k, v in (p.split("=") for p in coding.split(";"))}


def verbalize_condition(feature: str, op: str, threshold: float, entry: dict) -> str:
    """Texto da condição, por exemplo 'unidades curriculares aprovadas no 1º semestre: até 4'."""
    if entry["protegido"]:
        raise ProtectedAttributeError(f"Atributo protegido não pode ser verbalizado: {feature}")
    tpl = entry["template_verbalizacao"]
    if tpl:
        label, kind = tpl["rotulo"], tpl["tipo"]
        if kind == "contagem":
            if op == "<=" and tpl.get("rotulo_zero") and math.floor(threshold) == 0:
                count_condition(op, threshold)  # valida o limiar x,5
                return tpl["rotulo_zero"]  # p.ex. "nenhuma unidade curricular inscrita no 1º semestre"
            return f"{label}: {count_condition(op, threshold)}"
        if kind == "nota":
            return f"{label}: {grade_condition(op, threshold)}"
        if kind == "binario_sim_nao":
            assert 0 < threshold < 1, "flag binária com limiar fora de (0, 1)"
            return f"{label}: {'não' if op == '<=' else 'sim'}"
        raise ValueError(f"Tipo de template desconhecido: {kind}")
    # sem template explícito: texto literal e neutro (sem inventar significado)
    label = entry["descricao_pt"]
    if entry["binario_01"] and entry["flag_01_confirmada"]:
        return f"{label}: {_coding_labels(entry['codificacao_01'])[0 if op == '<=' else 1]}"
    return f"{label} (valor numérico, significado não validado): {grade_condition(op, threshold)}"
