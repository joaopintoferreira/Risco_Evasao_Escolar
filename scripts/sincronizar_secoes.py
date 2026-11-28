"""F12: regenera os ficheiros de seção em `docs/relatorio/` a partir de `artigo_final.tex` (a fonte integrada).

`desenvolvimento.tex`, `avaliacao.tex`, `limitacoes.tex`, `conclusao.tex` e `apendices.tex` são fatias de `artigo_final.tex`, delimitadas pelos comentários
`% ======== início de ...` e por `\\section{...}`; não se editam à mão (edita-se o `artigo_final.tex` e corre-se este script). O teste `tests/test_f12_sections_sync.py`
verifica que estão em sincronia.

Uso (na raiz do repositório): python scripts/sincronizar_secoes.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs/relatorio/overleaf/Evasão_Escolar___LLM_RAG/artigo_final.tex"
OUT = ROOT / "docs/relatorio"
HEADER = ("% Gerado por scripts/sincronizar_secoes.py a partir de artigo_final.tex (não editar à mão). Rascunho para o template SBC (sem preâmbulo). Português do Brasil.\n"
          "% Marcas em negrito: [V] verificado, [R] reportado, [I] inferência, [P] decisão de projeto, [?] por confirmar. Cada parágrafo traz % [essencial] ou % [cortável].\n\n")
SLICES = {  # ficheiro: (início, fim)
    "desenvolvimento": ("\\section{Desenvolvimento}", "% ======== início de docs/relatorio/avaliacao.tex"),
    "avaliacao": ("\\section{Avaliação}", "% ======== início de docs/relatorio/limitacoes.tex"),
    "limitacoes": ("\\section{Limitações}", "% ======== início de docs/relatorio/conclusao.tex"),
    "conclusao": ("\\section{Conclusão}", "\\begin{thebibliography}"),
    "apendices": ("\\section*{Apêndice A", "\\end{document}"),
}


def slices(text: str) -> dict:
    out = {}
    for name, (a, b) in SLICES.items():
        i = text.index(a)
        j = text.index(b, i)
        out[name] = HEADER + text[i:j].rstrip("\n") + "\n"
    return out


def main():
    for name, body in slices(SRC.read_text(encoding="utf-8")).items():
        (OUT / f"{name}.tex").write_text(body, encoding="utf-8")
        print("escrito", OUT / f"{name}.tex")


if __name__ == "__main__":
    main()
