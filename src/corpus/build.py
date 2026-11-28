"""F9a: construção do corpus (texto bruto -> texto limpo -> índice). Limpeza SÓ POR REMOÇÃO; cada remoção fica documentada.

Fundamentação: docs/DECISIONS.md §3ak (D7, F9a). Passos: `extract` (data/corpus/downloads/* -> data/corpus/raw/<id>.md, com cabeçalho: título, URL,
data de acesso, sha256 do conteúdo baixado) e `clean` (raw -> data/corpus/clean/<id>.md + data/corpus/corpus_index.csv + corpus_report.md), segundo
data/corpus/corpus_spec.yaml. Propriedade verificada por teste: o texto limpo, sem espaços, é uma SUBSEQUÊNCIA do texto bruto, sem espaços (nada
é acrescentado nem reescrito). Uso: `python -m src.corpus.build extract|clean`.
"""
import csv
import hashlib
import re
import subprocess
import sys
from pathlib import Path

import yaml

from src.common.config import ROOT
from src.corpus.htmltext import html_to_text

CORPUS = ROOT / "data/corpus"
SPEC = CORPUS / "corpus_spec.yaml"
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]")
INVISIBLE = re.compile("[\ufeff\u200b\u200d]")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
EMPTY_LABEL = re.compile(r"^(?:E-?mails?|Email):?\s*$", re.I)
EMPTY_MARK = re.compile(r"^[\s\-|#*]*$")
PAGE_MARK = re.compile(r"^\[página \d+\]$")
HYPH = re.compile(r"(?<=[A-Za-zÀ-ÿ])-\n[ \t]*(?=[A-Za-zÀ-ÿ])")
PDF_HEADER = [re.compile(r"^\d+\s{3,}\S.*$"), re.compile(r"^\S.*\s{3,}\d+$"), re.compile(r"^\s*\d+\s*$")]
FM = re.compile(r"\A---\n(.*?)\n---\n", re.S)


class CorpusError(ValueError):
    pass


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load_spec(path=SPEC) -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def front_matter(meta: dict) -> str:
    return "---\n" + "\n".join(f"{k}: {v}" for k, v in meta.items()) + "\n---\n"


def split_front_matter(text: str) -> tuple:
    m = FM.match(text)
    if not m:
        raise CorpusError("ficheiro sem cabeçalho")
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines())
    return meta, text[m.end():]


def pdf_to_text(path: Path, modo: str = "layout") -> str:
    """`pdftotext` (poppler), `-layout` ou ordem de leitura («raw»). Páginas separadas por «[página N]» (marcador da extração, removido na limpeza)."""
    cmd = ["pdftotext"] + (["-layout"] if modo == "layout" else []) + [str(path), "-"]
    out = subprocess.run(cmd, capture_output=True, check=True).stdout.decode("utf-8")
    pages = out.split("\f")
    if pages and not pages[-1].strip():
        pages = pages[:-1]
    return "\n".join(f"[página {i}]\n{p.strip(chr(10))}\n" for i, p in enumerate(pages, 1))


def extract(spec=None) -> list:
    spec = spec or load_spec(); (CORPUS / "raw").mkdir(exist_ok=True)
    out = []
    for f in spec["fontes"]:
        src = CORPUS / "downloads" / (f["id"] + (".pdf" if f["tipo"] == "pdf" else ".html"))
        raw = src.read_bytes()
        modo = (f.get("pdf") or {}).get("modo", "layout")
        text = pdf_to_text(src, modo) if f["tipo"] == "pdf" else html_to_text(raw)[1]
        meta = {"id": f["id"], "titulo": f["titulo"], "url": f["url"], "data_acesso": spec["data_acesso"], "sha256_raw": sha256_bytes(raw),
                "arquivo_baixado": str(src.relative_to(ROOT)), "extracao": f"pdftotext{' -layout' if modo == 'layout' else ' (ordem de leitura)'}" if f["tipo"] == "pdf" else "src/corpus/htmltext.py (biblioteca padrão)"}
        (CORPUS / "raw" / f"{f['id']}.md").write_text(front_matter(meta) + text, encoding="utf-8")
        out.append(meta)
    return out


# ---------- limpeza ----------

def _match(line: str, prefix: str, exact: bool = False) -> bool:
    return line.strip() == prefix if exact else line.strip().startswith(prefix)


def _find(lines, start, prefixes, exact=False):
    prefixes = [prefixes] if isinstance(prefixes, str) else prefixes
    for i in range(start, len(lines)):
        if any(_match(lines[i], p, exact) for p in prefixes):
            return i
    return None


def _chars(lines) -> int:
    return sum(len(x) + 1 for x in lines)


def apply_rule(lines: list, rule: dict) -> tuple:
    """(novas linhas, nº de linhas removidas, nº de caracteres removidos). Erro se a regra não casar."""
    m = rule["motivo"]
    if "remover_entre" in rule:
        r = rule["remover_entre"]; kept, i, removed_lines, removed_chars, hits = [], 0, 0, 0, 0
        while i < len(lines):
            if _match(lines[i], r["desde"]) and (hits == 0 or r.get("todas")):
                if r.get("ate_fim"):
                    j = len(lines)
                elif "ate_inclusivo" in r:
                    k = _find(lines, i + 1, r["ate_inclusivo"]); j = None if k is None else k + 1
                else:
                    key = "ate_exclusivo_exato" if "ate_exclusivo_exato" in r else "ate_exclusivo"
                    j = _find(lines, i + 1, r[key], exact=key.endswith("exato"))
                if j is None:
                    raise CorpusError(f"regra «{m}»: fim não encontrado")
                removed_lines += j - i; removed_chars += _chars(lines[i:j]); hits += 1; i = j
                continue
            kept.append(lines[i]); i += 1
        if hits == 0:
            raise CorpusError(f"regra «{m}»: início não encontrado ({r['desde']!r})")
        return kept, removed_lines, removed_chars
    if "remover_linhas" in rule:
        p = rule["remover_linhas"]["comeca_com"]; kept = [x for x in lines if not _match(x, p)]
        if len(kept) == len(lines):
            raise CorpusError(f"regra «{m}»: nenhuma linha começa com {p!r}")
        return kept, len(lines) - len(kept), _chars([x for x in lines if _match(x, p)])
    if "remover_texto" in rule:
        lit = rule["remover_texto"]["literal"]; n = sum(x.count(lit) for x in lines)
        if n == 0:
            raise CorpusError(f"regra «{m}»: texto não encontrado")
        return [x.replace(lit, "") for x in lines], 0, n * len(lit)
    if "remover_emails" in rule:
        r = rule["remover_emails"]; rx = re.compile(r["padrao"]); explicit = set(r.get("enderecos") or [])
        found = []

        def sub(mo):
            if rx.search(mo.group(0)) or mo.group(0) in explicit:
                found.append(mo.group(0)); return ""
            return mo.group(0)
        out = [EMAIL.sub(sub, x) for x in lines]
        if not found:
            raise CorpusError(f"regra «{m}»: nenhum e-mail casou")
        rule["_removidos"] = sorted(set(found))
        return out, 0, sum(len(x) for x in found)
    raise CorpusError(f"regra desconhecida: {rule}")


def apply_page_rule(pages: dict, rule: dict) -> tuple:
    """Regras por página do PDF (pages: {n: [linhas]}). Tipos: remover_paginas, remover_linhas_exatas, remover_sequencia (opções: paginas, a_partir_da_linha)."""
    m = rule["motivo"]; nl = nc = 0
    if "remover_paginas" in rule:
        for n in rule["remover_paginas"]:
            nl += len(pages[n]); nc += _chars(pages[n]); pages[n] = []
        return nl, nc
    spec = rule.get("remover_linhas_exatas") or rule["remover_sequencia"]
    which = spec.get("paginas") or sorted(pages); start = spec.get("a_partir_da_linha", 0)
    seq = [x for x in spec["linhas"]] if "remover_sequencia" in rule else None
    for n in which:
        ls = pages[n]
        # índices "de linha da página" contam só as linhas não vazias, como no diagnóstico
        nz = [i for i, x in enumerate(ls) if x.strip()]; pos = {i: k for k, i in enumerate(nz)}
        drop = set()
        if seq:
            for a in range(len(nz) - len(seq) + 1):
                if pos[nz[a]] >= start and all(ls[nz[a + b]].strip() == seq[b] for b in range(len(seq))):
                    drop.update(nz[a:a + len(seq)])
        else:
            for i in nz:
                if pos[i] >= start and ls[i].strip() in spec["linhas"]:
                    drop.add(i)
        nl += len(drop); nc += _chars([ls[i] for i in drop]); pages[n] = [x for i, x in enumerate(ls) if i not in drop]
    if nl == 0:
        raise CorpusError(f"regra de página «{m}»: nada removido")
    return nl, nc


def clean_text(src_id: str, tipo: str, body: str, rules: list, pdf: dict | None = None, page_rules: list | None = None) -> tuple:
    """(texto limpo, [{motivo, linhas, caracteres}]). PDF: páginas -> cabeçalho/numeração -> regras por página -> reunião de hífens -> regras gerais da fonte."""
    log = []
    if tipo == "pdf":
        pdf = pdf or {}
        raw_pages = re.split(r"(?m)^\[página \d+\]\n", body)[1:]
        pages = {n: p.split("\n") for n, p in enumerate(raw_pages, 1)}
        log.append({"motivo": "marcadores «[página N]» inseridos na extração", "linhas": len(pages), "caracteres": 0})
        if pdf.get("cabecalho"):
            hdr = 0
            for n, ls in pages.items():
                k = next((i for i, x in enumerate(ls) if x.strip()), None)
                if k is not None and any(rx.match(ls[k].strip("\n")) for rx in PDF_HEADER):
                    hdr += 1; pages[n] = ls[:k] + ls[k + 1:]
            log.append({"motivo": "cabeçalhos de página do PDF (número + título corrente)", "linhas": hdr, "caracteres": 0})
        if pdf.get("deslocamento_numero") is not None:
            cnt = 0
            for n, ls in pages.items():
                num = str(n - pdf["deslocamento_numero"])
                idx = [i for i, x in enumerate(ls) if x.strip() == num]
                if n - pdf["deslocamento_numero"] >= 1 and idx:
                    pages[n] = [x for i, x in enumerate(ls) if i != idx[-1]]; cnt += 1
            log.append({"motivo": "números de página impressos no PDF (linha isolada no fim da página)", "linhas": cnt, "caracteres": cnt})
        for r in page_rules or []:
            nl, nc = apply_page_rule(pages, r); log.append({"motivo": r["motivo"], "linhas": nl, "caracteres": nc})
        body = "\n".join("\n".join(pages[n]) for n in sorted(pages))
        if pdf.get("hifens"):
            n = len(HYPH.findall(body)); body = HYPH.sub("", body)
            log.append({"motivo": "hífens de translineação do PDF (palavra reunida; nada acrescentado)", "linhas": n, "caracteres": n})
        lines = [x.rstrip() for x in body.split("\n")]
    else:
        lines = body.split("\n")
    for r in rules:
        lines, nl, nc = apply_rule(lines, r)
        removed = r.get("_removidos")
        log.append({"motivo": r["motivo"] + (f" [{', '.join(removed)}]" if removed else ""), "linhas": nl, "caracteres": nc})
    text = "\n".join(lines)
    n_inv = len(INVISIBLE.findall(text)); text = INVISIBLE.sub("", text)
    if n_inv:
        log.append({"motivo": "caracteres invisíveis (U+FEFF, U+200B/200D)", "linhas": 0, "caracteres": n_inv})
    n_emoji = len(EMOJI.findall(text)); text = EMOJI.sub("", text)
    if n_emoji:
        log.append({"motivo": "emojis/pictogramas decorativos", "linhas": 0, "caracteres": n_emoji})
    lines = [re.sub(r"[ \t]+", " ", x).strip() if tipo != "pdf" else x.strip() for x in text.split("\n")]
    lines = [re.sub(r"\(\s*\)", "", x).strip() for x in lines]
    n_lab = sum(1 for x in lines if EMPTY_LABEL.match(x))
    lines = [x for x in lines if not EMPTY_LABEL.match(x)]
    if n_lab:
        log.append({"motivo": "rótulos «E-mail:» que ficaram sem endereço", "linhas": n_lab, "caracteres": n_lab})
    kept = [x for x in lines if not EMPTY_MARK.match(x) or x == ""]
    n_empty = sum(1 for x in lines if x and EMPTY_MARK.match(x))
    if n_empty:
        log.append({"motivo": "linhas só com marcadores vazios («-», «|», «#»)", "linhas": n_empty, "caracteres": n_empty})
    out, blank = [], 0
    for x in kept:
        blank = blank + 1 if not x else 0
        if blank <= 1:
            out.append(x)
    return "\n".join(out).strip() + "\n", log


def squash(s: str) -> str:
    return re.sub(r"\s+", "", s)


def is_subsequence(small: str, big: str) -> bool:
    it = iter(big)
    return all(ch in it for ch in small)


ABRANG = ("araranguá", "ufsc-geral", "florianópolis")
ABRANG_COLS = ["fonte", "secao", "inicio", "abrangencia_proposta", "certeza", "excluir_indice", "nota"]


def abrangencia_value(f: dict) -> str:
    """Valor da coluna `abrangencia` do índice: o valor único se todas as seções coincidem e a certeza é alta; «misto» se diferem; «a_validar» se há dúvida."""
    secs = f["secoes"]
    if any(x["certeza"] != "alta" for x in secs):
        return "a_validar"
    vals = {x["abrangencia"] for x in secs}
    return vals.pop() if len(vals) == 1 else "misto"


def clean(spec=None) -> list:
    spec = spec or load_spec(); (CORPUS / "clean").mkdir(exist_ok=True)
    rows, report, abr = [], [], []
    for f in spec["fontes"]:
        meta, body = split_front_matter((CORPUS / "raw" / f"{f['id']}.md").read_text(encoding="utf-8"))
        text, log = clean_text(f["id"], f["tipo"], body, f.get("regras") or [], f.get("pdf"), f.get("regras_pagina"))
        if not is_subsequence(squash(text), squash(body)):
            raise CorpusError(f"{f['id']}: o texto limpo não é subsequência do bruto (algo foi acrescentado ou reordenado)")
        for sec in f["secoes"]:
            if sec["abrangencia"] not in ABRANG + ("outro-campus", "nacional"):
                raise CorpusError(f"{f['id']}: abrangência inválida {sec['abrangencia']!r}")
            if sec["inicio"] != "*" and not re.search(rf"(?m)^{re.escape(sec['inicio'])}", text):
                raise CorpusError(f"{f['id']}: início de seção não encontrado no texto limpo: {sec['inicio']!r}")
            abr.append({"fonte": f["id"], "secao": sec["secao"], "inicio": sec["inicio"], "abrangencia_proposta": sec["abrangencia"], "certeza": sec["certeza"], "excluir_indice": "sim" if sec.get("no_indice") else "", "nota": sec.get("nota", "")})
        cmeta = {k: meta[k] for k in ("id", "titulo", "url", "data_acesso", "sha256_raw")}
        (CORPUS / "clean" / f"{f['id']}.md").write_text(front_matter(cmeta) + text, encoding="utf-8")
        limp = "; ".join(f"{x['motivo']} ({x['linhas']} linhas, {x['caracteres']} car.)" for x in log)
        rows.append({"id": f["id"], "titulo": f["titulo"], "setor": f["setor"], "url": f["url"], "data_acesso": spec["data_acesso"], "tipo": f["tipo"], "abrangencia": abrangencia_value(f),
                     "n_caracteres": len(text), "sha256_raw": meta["sha256_raw"], "sha256_limpo": sha256_bytes(text.encode("utf-8")), "limpeza": limp})
        report.append((f, len(body), len(text), len(body.split()), len(text.split()), log))
    cols = ["id", "titulo", "setor", "url", "data_acesso", "tipo", "abrangencia", "n_caracteres", "sha256_raw", "sha256_limpo", "limpeza"]
    with open(CORPUS / "corpus_index.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n"); w.writeheader(); w.writerows(rows)
    with open(CORPUS / "abrangencia.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=ABRANG_COLS, lineterminator="\n"); w.writeheader(); w.writerows(abr)
    (CORPUS / "corpus_report.md").write_text(render_report(report, abr), encoding="utf-8")
    return rows


def render_report(report: list, abr: list) -> str:
    L = ["# F9a: relatório do corpus (gerado por `python -m src.corpus.build clean`)", "",
         "> Limpeza **só por remoção** (validado: o texto limpo é subsequência do bruto). Nada foi resumido, reescrito ou completado. As regras estão em `data/corpus/corpus_spec.yaml`; "
         "o texto bruto em `data/corpus/raw/`, o limpo em `data/corpus/clean/`, o índice em `corpus_index.csv`. **Os autores validam o texto limpo (sobretudo o Manual) antes da F9b.**", "",
         "| Fonte | Bruto (car. / palavras) | Limpo (car. / palavras) | Mantido |", "|---|---|---|---|"]
    for f, nr, nc, wr, wc, _ in report:
        L.append(f"| {f['id']} | {nr} / {wr} | {nc} / {wc} | {100 * nc / nr:.0f}% |")
    L += ["", "## O que foi removido, por fonte", ""]
    for f, *_, log in report:
        L += [f"**{f['id']}** — {f['titulo']}", ""] + [f"- {x['motivo']}: {x['linhas']} linhas, {x['caracteres']} caracteres" for x in log] + [""]
    L += ["## Abrangência por fonte e por seção (PROPOSTA, para validação dos autores)", "",
          "Valores: `araranguá` | `ufsc-geral` | `florianópolis`; fora dessa lista, só quando nenhum serve: `outro-campus`, `nacional`. Onde a certeza é `a_validar`, é uma proposta, **não** uma decisão. "
          "A coluna `abrangencia` de `corpus_index.csv` só tem um valor quando todas as seções têm certeza alta (`misto` se diferem; `a_validar` se há dúvida).", "",
          "| Fonte | Seção | Proposta | Certeza | Nota |", "|---|---|---|---|---|"]
    L += [f"| {a['fonte']} | {a['secao']} | {a['abrangencia_proposta']} | {a['certeza']} | {a['nota']} |" for a in abr]
    L += ["", "## Dúvidas e lacunas (para os autores)", ""]
    for f, *_ in report:
        for d in f.get("duvidas") or []:
            L.append(f"- **{f['id']}:** {d}")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "extract":
        extract(); print("raw escrito")
    elif cmd == "clean":
        for r in clean(): print(r["id"], r["n_caracteres"])
    else:
        print(__doc__)
