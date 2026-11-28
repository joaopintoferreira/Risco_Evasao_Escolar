"""F4: validações do contexto (regras de consistência de CLAUDE.md §9.5 / DECISIONS.md §3j).

1) nenhum atributo protegido em qualquer bloco; 2) não acionável só no caminho explicativo; 3) fator acionável existe no
caminho real e é acionável no catálogo; 4) atributo ausente do caminho nunca é determinante; 5) sem afirmação de causalidade.
"""
import re

CAUSAL = re.compile(r"\b(causa|causas|causou|causam|causar|devido|porque|provoc\w*|culpa\w*|resulta\w*|leva a|levou)\b|por causa", re.I)
RECOMMEND = re.compile(r"\b(recomend\w*|deve\w*|precisa\w*|tente|procure|melhore|aumente|diminua|regularize|obtenha)\b", re.I)
EXTRA_PROTECTED_TERMS = (r"\bsexo\b", r"\bg[eê]nero\b", r"\bidade\b", r"\bnacionalidade\b", r"\bestado civil\b", r"\binternacional\b",
                         r"necessidades (educativas|educacionais) especiais")


class ContextValidationError(ValueError):
    pass


def protected_patterns(catalog_index: dict) -> list:
    pats = list(EXTRA_PROTECTED_TERMS)
    for name, e in catalog_index.items():
        if e["protegido"]:
            pats.append(re.escape(name.lower()))
            pats.append(re.escape(e["descricao_pt"].split("(")[0].strip().lower()))
    return pats


def validate_context(ctx, sp, catalog_index: dict) -> None:
    errors = []
    path_feats = {c.feature for c in sp.conditions}
    text_all = "\n".join(ctx.blocks.values()).lower()
    for pat in protected_patterns(catalog_index):
        if re.search(pat, text_all):
            errors.append(f"(1) termo de atributo protegido no contexto: {pat}")
    for c in list(ctx.conditions) + list(ctx.actionable):
        e = catalog_index[c.feature]
        if e["protegido"]:
            errors.append(f"(1) atributo protegido no contexto: {c.feature}")
        if c.feature not in path_feats:
            errors.append(f"(4) atributo fora do caminho real: {c.feature}")
        if not e["entra_no_caminho_explicativo"]:
            errors.append(f"(1) atributo sem permissão de explicação: {c.feature}")
    for c in ctx.actionable:
        e = catalog_index[c.feature]
        if not e["acionavel"]:
            errors.append(f"(2)(3) fator não acionável no bloco de fatores acionáveis: {c.feature}")
        if c.klass not in ("risco", "protetor"):
            errors.append(f"fator agregado neutro no bloco de fatores acionáveis: {c.feature}")
    if len({c.feature for c in ctx.actionable}) != len(ctx.actionable):
        errors.append("mais de uma linha por variável no bloco de fatores acionáveis")
    if [c.feature for c in ctx.conditions] != [c.feature for c in sp.conditions]:
        errors.append("(4) condições do contexto diferem do caminho real")
    for name in ("PREDIÇÃO", "CAMINHO", "FATORES ACIONÁVEIS"):
        if CAUSAL.search(ctx.blocks[name]):
            errors.append(f"(5) formulação causal no bloco {name}")
    for name in ("CAMINHO", "FATORES ACIONÁVEIS"):
        if RECOMMEND.search(ctx.blocks[name]):
            errors.append(f"formulação de recomendação no bloco {name}")
    if errors:
        raise ContextValidationError("; ".join(errors))
