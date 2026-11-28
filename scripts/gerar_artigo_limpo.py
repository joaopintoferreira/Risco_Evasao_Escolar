"""F12: gera `artigo_limpo.tex` a partir de `artigo_final.tex` (que não é alterado).

1. remove as marcas internas \\textbf{[V...]}, [R...], [P...], [I...] (com o texto interno) e os comentários LaTeX de linha inteira;
2. mantém visíveis \\textbf{[?...]} e \\textbf{[REF?...]};
3. aplica as clarificações para o leitor (REPLACEMENTS); cada uma tem de aplicar-se exatamente uma vez, senão o script falha;
4. escreve `docs/relatorio/pendencias_artigo.md` (linha e frase de cada marca [?] / [REF?]).

Uso (na raiz do repositório): python scripts/gerar_artigo_limpo.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "docs/relatorio/overleaf/Evasão_Escolar___LLM_RAG"
SRC, OUT, PEND = DIR / "artigo_final.tex", DIR / "artigo_limpo.tex", ROOT / "docs/relatorio/pendencias_artigo.md"

MARK = re.compile(r"\\textbf\{\[[VRPI](?![A-Za-z?])")      # [V], [R], [P], [I]; não apanha [REF?
KEEP = re.compile(r"\\textbf\{\[(\?|REF\?)")


def _close(s, start):
    """índice da chave que fecha o \\textbf{ que começa em start."""
    d, j = 0, start + len("\\textbf")
    while True:
        c = s[j]
        if c == "\\":
            j += 2
            continue
        d += (c == "{") - (c == "}")
        if d == 0:
            return j
        j += 1


def strip_marks(src):
    out, i, n = [], 0, 0
    while True:
        m = MARK.search(src, i)
        if not m:
            out.append(src[i:]); break
        end = _close(src, m.start())
        out.append(src[i:m.start()]); i = end + 1; n += 1
        nxt = src[i:i + 1]
        if out[-1].endswith(" ") and (nxt in (" ", "\n", ".", ",", ";", ":", ")", "")):
            out[-1] = out[-1][:-1]
    text = "".join(out)
    text = "\n".join(l for l in text.split("\n") if not re.match(r"^\s*%", l))
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = text.replace("( ", "(")
    return text, n


# clarificações para o leitor externo (siglas internas, definições). Cada par aplica-se exatamente uma vez.
REPLACEMENTS = [
    ("era opcional desde a F7 e consta", "era opcional desde a etapa de execução do modelo e consta"),
    ("maximizando F2 (0,147) e F1 (0,434)",
     "maximizando duas medidas: a F2 (que pesa o \\emph{recall} mais que a precisão), com limiar 0,147, e a F1 (média harmônica de precisão e \\emph{recall}), com limiar 0,434"),
    ("(4) resposta da condição C2.", "(4) resposta da condição com contexto completo e comportamento (C2)."),
    ("3 perguntas fixas e 5 condições,",
     "3 perguntas fixas (Q1, «Como posso me organizar melhor nas próximas semanas para ir bem no curso?»; Q2, «Estou com dificuldade em acompanhar o curso. O que você me sugere fazer?»; Q3, «Quais serviços ou apoios da universidade eu poderia procurar?») e 5 condições,"),
    ("(pergunta Q2) não são cobertos",
     "(pergunta Q2, sobre dificuldade em acompanhar o curso; as três perguntas estão na Subseção~\\ref{sec:metodologia}) não são cobertos"),
    ("em ao menos 0,05 de MRR@5 nas consultas",
     "em ao menos 0,05 de MRR@5 (\\emph{Mean Reciprocal Rank} nos cinco primeiros resultados: média, entre as consultas, de 1/posição do primeiro material relevante, ou 0 se nenhum aparece) nas consultas"),
]


def pendencias(text):
    out = ["# Pendências visíveis em artigo_limpo.tex", "",
           "Geradas por `scripts/gerar_artigo_limpo.py` (linhas de `artigo_limpo.tex`). `[?]` = por decidir ou confirmar pelos autores; `[REF?]` = dados da referência por confirmar nos originais. Estas marcas ficam visíveis no artigo.", ""]
    n = 0
    lines = text.split("\n")
    bib_start = next(i for i, x in enumerate(lines, 1) if "\\begin{thebibliography}" in x)
    for ln, l in enumerate(lines, 1):
        for m in KEEP.finditer(l):
            mark = l[m.start():_close(l, m.start()) + 1]
            a = max(l.rfind(". ", 0, m.start()), l.rfind("; ", 0, m.start()))
            ctx = l[a + 2 if a >= 0 else 0:m.start()].strip()
            if len(ctx) < 15 and a > 0:
                a2 = l.rfind(". ", 0, a)
                ctx = l[a2 + 2 if a2 >= 0 else 0:m.start()].strip()
            n += 1
            key = next((re.search(r"\\bibitem\{([^}]*)\}", x).group(1) for x in reversed(lines[:ln]) if "\\bibitem{" in x), None) if ln > bib_start else None
            where = f"referência `{key}`" if key else "texto"
            out.append(f"{n}. **linha {ln}** ({where}), `{mark}`\n   - {'' if key else 'frase: '}{ctx[-500:]}\n")
    return "\n".join(out), n


def main():
    text, n = strip_marks(SRC.read_text(encoding="utf-8"))
    for a, b in REPLACEMENTS:
        assert text.count(a) == 1, f"substituição não aplicável exatamente uma vez ({text.count(a)}): {a[:60]}"
        text = text.replace(a, b)
    OUT.write_text(text, encoding="utf-8")
    md, k = pendencias(text)
    PEND.write_text(md, encoding="utf-8")
    print(f"marcas internas removidas: {n}; pendências visíveis: {k}")


if __name__ == "__main__":
    main()
