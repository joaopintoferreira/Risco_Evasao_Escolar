"""F9a: HTML -> texto simples com a biblioteca padrão (sem dependências novas). Só converte; NÃO limpa (a limpeza é um passo à parte, só por remoção).

Fundamentação: docs/DECISIONS.md §3ak. Cabeçalhos viram `#`; itens de lista `- `; células de tabela unidas por ` | `; hiperligações http(s) com texto visível ficam como
`texto (URL)` (o href original, sem alteração); `mailto:`, `tel:` e âncoras `#` não acrescentam nada (o texto visível já é o contacto). `script`, `style`, `noscript`, `svg`, `template` e comentários são ignorados.
"""
import re
from html.parser import HTMLParser

SKIP = {"script", "style", "noscript", "svg", "template", "head"}
BLOCK = {"p", "div", "section", "article", "main", "header", "footer", "nav", "aside", "ul", "ol", "li", "table", "tr", "br", "form", "fieldset", "blockquote", "pre", "dl", "dt", "dd", "figure", "hr"}
HEAD = {f"h{i}": i for i in range(1, 7)}


class _P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0
        self._href = []
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self._in_title = True
        if tag in SKIP and tag != "head":
            self.skip += 1
        if tag == "head":
            self.skip += 1
        if self.skip:
            return
        if tag == "a":
            self._a_start = len(self.out)
            h = dict(attrs).get("href") or ""
            self._href.append(h if re.match(r"https?://", h) else "")
        if tag in HEAD:
            self.out.append("\n\n" + "#" * HEAD[tag] + " ")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag in ("td", "th"):
            self.out.append(" | ")
        elif tag in BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if tag == "a" and self._href:
            h = self._href.pop()
            txt = "".join(self.out[self._a_start:]).strip() if hasattr(self, "_a_start") else ""
            if h and txt and h.rstrip("/") not in txt:
                self.out.append(f" ({h})")
            elif h and not txt:                       # âncora só com imagem (ícone): fica a URL em linha própria, antes do rótulo que se segue
                self.out.append(f"\n({h})\n")
        if tag in HEAD:
            self.out.append("\n\n")
        elif tag in BLOCK or tag in ("td", "th"):
            self.out.append("\n" if tag in BLOCK else "")

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if not self.skip:
            self.out.append(data)


def html_to_text(raw: bytes) -> tuple:
    """(título da página, texto). O título vem de <title>."""
    p = _P(); p.feed(raw.decode("utf-8", errors="replace")); p.close()
    text = "".join(p.out).replace("\xa0", " ")
    lines = []
    for ln in text.splitlines():
        ln = re.sub(r"[ \t]+", " ", ln).strip()
        ln = re.sub(r"^(\|\s*)+", "", ln).strip() if ln.startswith("|") else ln
        lines.append(ln)
    out, blank = [], 0
    for ln in lines:
        blank = blank + 1 if not ln else 0
        if blank <= 1:
            out.append(ln)
    return re.sub(r"\s+", " ", p.title).strip(), "\n".join(out).strip() + "\n"
