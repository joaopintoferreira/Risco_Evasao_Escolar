"""F12: rascunhos LaTeX de Avaliação, Limitações e Conclusão (`docs/relatorio/`): cada parágrafo marcado, números presentes nos relatórios de base, sem afirmações proibidas.

Fundamentação: docs/DECISIONS.md §3an; reports/f12_afirmacoes_nao_suportadas.md. Não exige LaTeX instalado.
"""
import re

import pytest

from src.common.config import ROOT

FILES = ["avaliacao", "limitacoes", "conclusao"]
REPORTS = ["f12_resultados_consolidados", "f12_sensibilidade_f9", "f12_equidade", "f12_prompts_identicos"]
STRUCT = ("\\section", "\\subsection", "\\subsubsection", "\\label", "\\begin", "\\end", "\\caption", "\\centering", "\\small", "\\medskip", "\\toprule", "\\midrule", "\\bottomrule")


def tex(name):
    return (ROOT / f"docs/relatorio/{name}.tex").read_text(encoding="utf-8")


def body(name):
    """Texto sem as linhas de comentário LaTeX."""
    return "\n".join(ln for ln in tex(name).split("\n") if not ln.lstrip().startswith("%"))


@pytest.mark.parametrize("name", FILES)
def test_braces_and_environments_balanced(name):
    t = tex(name)
    assert t.count("{") == t.count("}") and t.count("\\begin{") == t.count("\\end{")
    assert "\\documentclass" not in body(name) and "\\usepackage" not in body(name)             # sem preâmbulo


@pytest.mark.parametrize("name", FILES)
def test_every_paragraph_is_marked_essential_or_cuttable(name):
    blocks = [b for b in re.split(r"\n\s*\n", tex(name)) if b.strip()]
    prose = 0
    for b in blocks:
        lines = [ln.strip() for ln in b.split("\n") if ln.strip()]
        text = [ln for ln in lines if not ln.startswith("%") and "&" not in ln and not ln.startswith(STRUCT) and len(ln) > 60 and (ln[0].isalpha() or ln.startswith(("\\textbf", "\\textit")))]
        if text:
            prose += 1
            assert any(ln.startswith("%") and ("[essencial]" in ln or "[cortável]" in ln) for ln in lines), f"{name}: parágrafo sem marca: {text[0][:60]}"
    assert prose >= 4


@pytest.mark.parametrize("name", FILES)
def test_no_forbidden_claims(name):
    t = body(name).lower()
    for bad in ("foi treinado com os perfis", "ajustado com os perfis", "forte desbalanceamento", "comparamos vários", "holdout_indices", "final=true"):
        assert bad not in t, bad
    assert "reduz a invenção" not in t.replace("não reduziu a invenção", "").replace("não se mostrou que reduza a invenção", "").replace("que o rag reduz a invenção", "")


def test_rag_sentence_has_the_required_numbers():
    c, a = tex("conclusao"), tex("avaliacao")
    assert "6 de 15" in c and "3 de 15" in c and "+1,00" in c and "nunca nomeia" in c and "não se mostrou que reduza a invenção de serviços" in c
    assert "não reduziu a invenção de serviços" in a and "6 de 15" in a and "3 de 15" in a


def test_numbers_come_from_the_base_reports():
    base = "\n".join((ROOT / f"reports/{r}.md").read_text(encoding="utf-8") for r in REPORTS)
    base += "\n" + (ROOT / "experiments/f9/human/f9_human_report.md").read_text(encoding="utf-8")                 # concordância da F9 (autorizada)
    for f in ("experiments/judge/judge_analysis.md", "experiments/judge/validacao_b/validacao_b_resultados.md"):  # juiz (autorizado); os relatórios usam ponto decimal
        base += "\n" + re.sub(r"(\d)\.(\d)", r"\1,\2", (ROOT / f).read_text(encoding="utf-8"))
    allow = {"0,3", "0,7", "0,05", "0,147", "0,434", "0,8", "0,5", "1,2"}                     # parâmetros de configuração, não de relatório
    miss = []
    for name in FILES + ["apendices"]:                                                           # apêndices: tabelas movidas do corpo, mesma verificação
        for m in re.finditer(r"(?<![\w.])[-+$]*(\d{1,3}(?:\.\d{3})*|\d+),\d+", tex(name).replace("$-$", "-")):
            num = m.group(0).lstrip("+$-").replace(".", "")
            if num in allow:
                continue
            raw = m.group(0).lstrip("+$-")
            alt = "0," + raw.replace(",", "") if float(raw.replace(",", ".")) >= 10 else raw           # percentagem 50,3 ↔ proporção 0,503
            if raw not in base and num not in base.replace(".", "") and alt not in base:
                miss.append((name, raw))
    assert not miss, sorted(set(miss))
