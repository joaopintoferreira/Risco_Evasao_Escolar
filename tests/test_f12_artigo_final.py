"""F12: `docs/relatorio/overleaf/.../artigo_final.tex` (integração do rascunho; o `artigo.tex` original não é alterado por este código).

Verificações estruturais, sem LaTeX instalado: chaves e ambientes equilibrados, rótulos e referências coerentes, citações com \\bibitem, ordem das seções,
ausência de afirmações desatualizadas ou proibidas e presença das marcas de rascunho. Salta se a pasta do Overleaf (não versionada) não existir.
"""
import collections
import re

import pytest

from src.common.config import ROOT

P = ROOT / "docs/relatorio/overleaf/Evasão_Escolar___LLM_RAG/artigo_final.tex"
pytestmark = pytest.mark.skipif(not P.exists(), reason="pasta do Overleaf não presente")


@pytest.fixture(scope="module")
def t():
    return P.read_text(encoding="utf-8")


def test_balanced_and_labels_consistent(t):
    assert t.count("{") == t.count("}") and t.count("\\begin{") == t.count("\\end{")
    labels = re.findall(r"\\label\{([^}]+)\}", t)
    assert not [k for k, v in collections.Counter(labels).items() if v > 1]
    assert set(re.findall(r"\\ref\{([^}]+)\}", t)) <= set(labels)
    keys = set(re.findall(r"\\bibitem\{([^}]+)\}", t))
    assert {k for c in re.findall(r"\\cite\{([^}]+)\}", t) for k in c.split(",")} <= keys


def test_section_order(t):
    assert re.findall(r"\\section\{([^}]+)\}", t) == ["Introdução", "Trabalhos Relacionados", "Fundamentação Teórica", "Desenvolvimento", "Avaliação", "Limitações", "Conclusão"]
    assert "Considerações Finais" not in t
    subs = re.findall(r"\\subsection\{([^}]+)\}", t)
    assert subs.index("Arquitetura") < subs.index("Escolhas finais e justificativas") < subs.index("Implementação")


def test_outdated_or_false_statements_removed(t):
    for bad in ("forte desbalanceamento", "não foram executados treinamentos", "permanecem como etapas futuras", "Nenhum item é classificado como implementado", "78 de 100 estudantes", "omitidos do contexto)", "propor e fundamentar a arquitetura"):
        assert bad not in t, bad
    # a tabela de opções e escolhas foi retirada do corpo (o texto da 4.2 fica com a justificativa): a verificação passa a valer para toda a seção Desenvolvimento
    assert "desbalanceamento moderado" in t and "Status" not in t.split("\\section{Desenvolvimento}")[1].split("\\section{Avaliação}")[0]


def test_marks_and_rag_statement_kept(t):
    for m in ("[V", "[R", "[P", "[I", "[?", "% [essencial]", "% [cortável]"):
        assert m in t, m
    assert "não reduziu a invenção de serviços" in t and "6 de 15" in t and "3 de 15" in t
    assert "RAG reduz a invenção" not in t.replace("não} permitem afirmar que o RAG reduz a invenção", "")


def test_no_holdout_or_protected_leak(t):
    assert "holdout_indices" not in t and "final=True" not in t


def test_fechamento_edits_present_and_removed(t):
    """Fecho (Partes A, B, D, E): frases retiradas, declaração única do assistente de IA, apêndices e caixa legível."""
    prose = "\n".join(ln for ln in t.split("\n") if not ln.lstrip().startswith("%"))                 # os comentários não vão para o artigo
    for gone in ("código de geração ao vivo", "Entrega 2", "na linha do planejamento do artigo", "a orientação recebida do professor", "teste trivial", "aspecto no navegador", "\\label{tab:escolhas}"):
        assert gone not in prose, gone
    assert t.count("\\label{sec:ia}") == 1 and "\\subsubsection{Uso de assistente de IA}" in t
    decl = prose.split("\\subsubsection{Uso de assistente de IA}")[1].split("\\section{Avaliação}")[0]
    assert "Claude" not in prose.replace(decl, "")                                                 # todas as menções ficam dentro da declaração da 4.3.5
    assert decl.count("Claude") == 4 and decl.count("Claude Code") == 2 and decl.count("(Claude)") == 1  # código/detetores/regras (Claude Code), R1-R3 (Claude) e texto do artigo (Claude e Claude Code)
    # (iii) fora da 4.3.5, «assistente de IA» só aparece em linhas (parágrafos) que remetem à Subseção da declaração
    outside = prose.replace(decl, "").replace("\\subsubsection{Uso de assistente de IA}", "")
    for ln in outside.split("\n"):
        if "assistente de IA" in ln:
            assert "\\ref{sec:ia}" in ln, ln[:80]
    # a declaração (texto dos autores) traz os números do aceite em bloco
    for k in ("63 das 127 células", "35 na Q3 e 28 na Q2", "20 na Q3 e 44 na Q2", "regras R1 a R3"):
        assert k in decl, k
    assert "assistente de programação (Claude Code)" not in t.split("\\subsubsection{Uso de assistente de IA}")[1].split("\\section{Avaliação}")[0].replace("Um assistente de programação baseado em modelo de linguagem (Claude Code)", "")
    assert "\\hypersetup{hidelinks}" in t and "\\small\\rmfamily\\raggedright" in t
    for k in ("[PREDIÇÃO]", "[CAMINHO]", "[FATORES ACIONÁVEIS]", "[LIMITAÇÕES E POLÍTICA]"):
        assert "\\textbf{" + k + "}" in t, k
    assert re.findall(r"\\section\*\{(Apêndice [A-E])", t) == ["Apêndice A", "Apêndice B", "Apêndice C", "Apêndice D", "Apêndice E"]
    for lab in ("tab:hashes", "tab:conc9", "tab:controles", "tab:eq-completa"):
        assert t.index("\\label{" + lab + "}") > t.index("\\begin{thebibliography}"), lab         # tabelas movidas para os apêndices
    assert "versão B" in t and "comunica a faixa de risco ao estudante" in t
