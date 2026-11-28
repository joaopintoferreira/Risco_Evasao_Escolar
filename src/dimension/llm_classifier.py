"""F7: classificador de dimensão por LLM (D4, parte LLM). DESLIGADO por omissão; só o autor o ativa.

Fundamentação: Transc. T4 ("talvez o próprio LLM consiga"); CLAUDE.md §9.3: "entregar ao LLM a ramificação em formato estruturado e
pedir saída restrita (acadêmica | financeira | mista), temperatura 0" e "comparar as duas (concordância, matriz de confusão) e inspecionar
manualmente os desacordos". Temperatura 0 = geração greedy (`do_sample=False`). A regra de referência (B1) não é alterada.
O texto do prompt e a definição curta das duas dimensões são propostas [P]; a saída restrita tem só três valores, como em §9.3,
por isso os estudantes que a regra classifica `sem_fator` (nenhuma condição de risco) são reportados à parte e fora da concordância.
"""
import json
import unicodedata

from src.context.templates import verbalize_condition

LABELS = ("academica", "financeira", "mista")
PROMPT = """Tarefa de classificação. Abaixo está a sequência de condições percorrida por um modelo de árvore de decisão, em formato JSON.
Cada condição tem a classe "risco" (a fração de evasão observada aumentou), "protetor" (diminuiu) ou "neutra" (variação pequena).
Classifique a dimensão predominante do risco com base nas condições de classe "risco":
- academica: condições sobre desempenho e atividade nas unidades curriculares (aprovadas, inscritas, avaliações, notas);
- financeira: condições sobre mensalidades, dívida ou bolsa;
- mista: há condições de risco das duas dimensões, sem predomínio claro de uma delas.
Responda com UMA única palavra: academica, financeira ou mista. Não escreva mais nada.

Condições:
{branch}"""
CLASS_NAME = {"risco": "risco", "protetor": "protetor", "neutro": "neutra"}


def branch_json(sp, catalog_index: dict) -> str:
    items = [{"n": i, "condicao": verbalize_condition(c.feature, c.op, c.threshold, catalog_index[c.feature]), "classe": CLASS_NAME[c.klass]}
             for i, c in enumerate(sp.conditions, 1)]
    return json.dumps(items, ensure_ascii=False, indent=1)


def build_prompt(sp, catalog_index: dict) -> str:
    return PROMPT.format(branch=branch_json(sp, catalog_index))


def parse_label(text: str) -> str:
    """Primeira palavra, sem acento/pontuação, em minúsculas. Fora do conjunto restrito -> 'invalido' (não é corrigido)."""
    w = unicodedata.normalize("NFKD", text.strip().split()[0] if text.strip() else "").encode("ascii", "ignore").decode().lower().strip(".,;:!\"'*")
    return w if w in LABELS else "invalido"


def compare(rows: list) -> dict:
    """rows: [{leaf, rule, llm}]. Concordância só onde a regra não é sem_fator; matriz de confusão regra x LLM; desacordos listados."""
    comp = [r for r in rows if r["rule"] != "sem_fator"]
    agree = sum(r["rule"] == r["llm"] for r in comp)
    matrix: dict = {}
    for r in comp:
        matrix.setdefault(r["rule"], {}).setdefault(r["llm"], 0)
        matrix[r["rule"]][r["llm"]] += 1
    return {"n_compared": len(comp), "n_agree": agree, "agreement": (agree / len(comp)) if comp else None, "confusion_rule_x_llm": matrix,
            "disagreements": [r for r in comp if r["rule"] != r["llm"]], "n_invalid": sum(r["llm"] == "invalido" for r in rows),
            "sem_fator_leaves_not_compared": [{"leaf": r["leaf"], "llm": r["llm"]} for r in rows if r["rule"] == "sem_fator"]}
