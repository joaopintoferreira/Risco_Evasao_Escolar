"""F9b: divisão do texto limpo do corpus em chunks (por secção/cabeçalho, ~150–350 palavras, sem partir frases).

Fundamentação: docs/DECISIONS.md §3ak (F9b); Art. §3.6 (RAG). O texto de cada chunk é o texto LIMPO tal como está (a única alteração é a união de linhas dentro de um
parágrafo que precisou de ser partido por frases). Cada chunk fica dentro de UMA secção da tabela de abrangência (`corpus_spec.yaml`), que dá `abrangencia` e
`no_indice`. `no_indice` é DERIVADO: abrangência fora de `f9.indice_primario`, ou a secção marcada `no_indice: true` no spec (marcação de índice; o texto limpo não muda).
Ids estáveis `<fonte>#<n>` (n = 1, 2, ... na ordem do texto).
"""
import hashlib
import json
import re
from pathlib import Path

from src.common.config import ROOT, load_config
from src.corpus.build import CORPUS, split_front_matter, load_spec

MD_HEAD = re.compile(r"^(#{1,6}) +\S")
COLON_HEAD = re.compile(r"^\.\.:: +\S")
NUM_HEAD = re.compile(r"^\d+(\.\d+)*\.? +[A-ZÀ-Ú0-9“\"]")
END_PUNCT = re.compile(r"[.;:,?!]$")
CARD_FIELDS = ("O que é oferecido?", "Contato", "Público-alvo", "Horário de funcionamento")  # campos de «cartão de serviço» (Acolhe): o nome do serviço é a linha anterior
TAIL_TOLERANCE = 1.2   # o último chunk curto de uma secção pode fundir-se ao anterior até 1,2 × max_words (para não deixar um fragmento de poucas palavras)
SENT = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-Ú0-9“\"•\-(])")


def words(s: str) -> int:
    return len(s.split())


def _is_heading_line(line: str) -> bool:
    l = line.strip()
    if MD_HEAD.match(l) or COLON_HEAD.match(l):
        return True
    return bool(NUM_HEAD.match(l)) and len(l) <= 90 and not END_PUNCT.search(l.rstrip("?")) or bool(re.match(r"^\d+(\.\d+)+ +\S", l) and len(l) <= 110 and l.endswith("?"))


def _blocks(text: str) -> list:
    """Parágrafos (separados por linha em branco), cortados também onde uma linha de cabeçalho (`#`, `..::`, numerada) começa a meio de um parágrafo.
    `head`: o bloco começa por cabeçalho, ou é uma linha única que dá o nome a um «cartão de serviço» (a linha seguinte é um campo: Contato, O que é oferecido?, ...)."""
    paras = [b.strip("\n") for b in re.split(r"\n\s*\n", text) if b.strip()]
    raw = []
    for b in paras:
        cur = []
        for l in b.split("\n"):
            if cur and _is_heading_line(l):
                raw.append("\n".join(cur)); cur = []
            cur.append(l)
        raw.append("\n".join(cur))
    out = []
    for i, b in enumerate(raw):
        lines = [x for x in b.split("\n") if x.strip()]
        first = lines[0].strip()
        nxt = raw[i + 1].strip().split("\n")[0].strip() if i + 1 < len(raw) else ""
        card = len(lines) == 1 and words(first) <= 25 and not END_PUNCT.search(first) and not first.startswith(("-", "•", "(", "http")) and nxt.startswith(CARD_FIELDS)
        head = _is_heading_line(first) or card
        out.append({"text": b, "head": bool(head), "title": re.sub(r"^[#. :]+", "", first).strip() if head else None})
    return out


OFFER = "O que é oferecido?"


def _mark_cards(blocks: list) -> list:
    """Anota (in place) `card` (nome de serviço seguido de campo), `service` (cartão cujo bloco seguinte começa por «O que é oferecido?») e `label` (rótulo de categoria: linha única
    curta, sem pontuação final, que não é cartão e precede um cartão ou um cabeçalho `#`). Usado só no modo `um_servico_por_chunk` e na verificação de mistura de serviços."""
    for i, b in enumerate(blocks):
        lines = [x for x in b["text"].split("\n") if x.strip()]
        first = lines[0].strip(); nxt = blocks[i + 1] if i + 1 < len(blocks) else None
        if b["head"] and len(lines) == 1 and not _is_heading_line(first) and "http" in first:
            b["head"] = False                                               # «cartão» falso: linha com URL (ex.: tutorial dentro de «Horário de funcionamento»)
        b["card"] = bool(b["head"]) and len(lines) == 1 and not MD_HEAD.match(first) and not COLON_HEAD.match(first) and not NUM_HEAD.match(first)
        b["service"] = b["card"] and nxt is not None and nxt["text"].lstrip().startswith(OFFER)
    for i, b in enumerate(blocks):
        lines = [x for x in b["text"].split("\n") if x.strip()]; nxt = blocks[i + 1] if i + 1 < len(blocks) else None
        b["label"] = (not b["head"]) and len(lines) == 1 and words(lines[0]) <= 8 and not END_PUNCT.search(lines[0].strip()) and "–" not in lines[0] and nxt is not None and (nxt["card"] or bool(MD_HEAD.match(nxt["text"].strip())))
    return blocks


def chunk_section_strict(text: str, title: str, max_words: int) -> list:
    """Modo `um_servico_por_chunk` (Emenda E2, docs/DECISIONS.md §3ak): a fronteira de cada serviço (cartão com «O que é oferecido?») é respeitada: um chunk nunca contém dois
    serviços. Rótulos de categoria e cabeçalhos de linha única ficam como prefixo do cartão seguinte. Cartões sem «O que é oferecido?» (listas de equipamentos: UBS, UPA, ...) agrupam-se
    entre si até `max_words`, dentro do mesmo grupo (novo rótulo/cabeçalho abre grupo novo). Sem fusão do último chunk curto, sem mínimo de palavras e (Emenda E3) sem teto de palavras para um serviço: um serviço = um chunk, mesmo acima de `max_words`. Texto inalterado."""
    blocks = _mark_cards(_blocks(text)); units, prefix = [], []
    for i, b in enumerate(blocks):
        single_head = b["head"] and not b["card"] and "\n" not in b["text"].strip()
        if b["label"] or single_head:
            prefix.append(b); continue
        if b["card"] or b["head"] or not units:
            units.append({"title": b["title"] or title, "blocks": [x["text"] for x in prefix] + [b["text"]], "service": b["service"], "card": b["card"], "grouped": bool(prefix)}); prefix = []
        else:
            if prefix:                                                      # cabeçalho/rótulo seguido de texto simples: pertence à unidade anterior, na ordem do texto
                units[-1]["blocks"].extend(x["text"] for x in prefix); prefix = []
            units[-1]["blocks"].append(b["text"])
    if prefix:
        units[-1]["blocks"].extend(x["text"] for x in prefix) if units else None
    chunks, cur_t, cur, cur_service = [], None, [], False

    def close():
        nonlocal cur_t, cur, cur_service
        if cur:
            chunks.append((cur_t, "\n\n".join(cur)))
        cur_t, cur, cur_service = None, [], False
    for u in units:
        blks = u["blocks"] if u["service"] else _split_long(u["blocks"], max_words)   # Emenda E3: um serviço = um chunk, sem teto de palavras
        uw = sum(words(x) for x in blks)
        new_group = u["service"] or cur_service or u["grouped"] or not u["card"] or (cur and words("\n\n".join(cur)) + uw > max_words)
        if cur and new_group:
            close()
        if uw > max_words and not u["service"]:
            close()
            for x in blks:
                if cur and words("\n\n".join(cur)) + words(x) > max_words:
                    close()
                if not cur:
                    cur_t = u["title"]
                cur.append(x)
            cur_service = u["service"]
            close()
            continue
        if not cur:
            cur_t = u["title"]
        cur.extend(blks); cur_service = cur_service or u["service"]
    close()
    return chunks


def _units(blocks: list, default_title: str) -> list:
    """Unidades = título + blocos seguintes até ao próximo título. Cada unidade: {title, blocks}."""
    units, cur = [], {"title": default_title, "blocks": []}
    for b in blocks:
        if b["head"]:
            if cur["blocks"]:
                units.append(cur)
            cur = {"title": b["title"], "blocks": [b["text"]]}
        else:
            cur["blocks"].append(b["text"])
    if cur["blocks"]:
        units.append(cur)
    return units


def _split_long(pieces: list, max_words: int) -> list:
    """Parte um bloco com mais de max_words palavras em frases (junta as linhas desse bloco; nada é cortado a meio de uma frase)."""
    out = []
    for p in pieces:
        if words(p) <= max_words:
            out.append(p); continue
        flat = re.sub(r"\s*\n\s*", " ", p) if SENT.search(re.sub(r"\s*\n\s*", " ", p)) else None
        parts = SENT.split(flat) if flat else p.split("\n")
        cur = ""
        for s in parts:
            if cur and words(cur) + words(s) > max_words:
                out.append(cur.strip()); cur = ""
            cur += (" " if cur and flat else "\n" if cur else "") + s
        if cur.strip():
            out.append(cur.strip())
    return out


def chunk_section(text: str, title: str, min_words: int, max_words: int) -> list:
    """[(titulo, texto)] para o texto de UMA secção."""
    chunks, cur_t, cur = [], None, []

    def close():
        nonlocal cur_t, cur
        if cur:
            chunks.append((cur_t, "\n\n".join(cur))); cur_t, cur = None, []
    for u in _units(_blocks(text), title):
        blocks = _split_long(u["blocks"], max_words)
        uw = sum(words(b) for b in blocks)
        if uw <= max_words:
            if cur and words("\n\n".join(cur)) + uw > max_words:
                close()                                                     # a unidade não cabe: fecha o chunk (mesmo curto; a fusão final corrige o último)
            if not cur:
                cur_t = u["title"]
            cur.extend(blocks)
        else:                                                              # unidade grande: empacota por blocos
            close()
            for b in blocks:
                if cur and words("\n\n".join(cur)) + words(b) > max_words:
                    close()
                if not cur:
                    cur_t = u["title"]
                cur.append(b)
    close()
    # funde um chunk final curto no anterior se couber
    merged = []
    for t, x in chunks:
        if merged and words(x) < min_words and words(merged[-1][1]) + words(x) <= TAIL_TOLERANCE * max_words:
            merged[-1] = (merged[-1][0], merged[-1][1] + "\n\n" + x)
        else:
            merged.append((t, x))
    return merged


def section_spans(src_id: str, body: str, secoes: list) -> list:
    """[(secao_spec, texto_da_secao)]: o texto limpo cortado nos inícios de secção do spec (primeira ocorrência de ^inicio)."""
    starts = []
    for s in secoes:
        m = re.search(rf"(?m)^{re.escape(s['inicio'])}", body)
        if not m:
            raise ValueError(f"{src_id}: início de secção não encontrado: {s['inicio']!r}")
        starts.append(m.start())
    if starts != sorted(starts):
        raise ValueError(f"{src_id}: secções fora de ordem")
    starts[0] = 0
    return [(s, body[a:b]) for s, a, b in zip(secoes, starts, starts[1:] + [len(body)])]


def build_chunks(cfg: dict | None = None) -> list:
    cfg = cfg or load_config(); f9 = cfg["f9"]; spec = load_spec(ROOT / f9["corpus_spec"]); primary = set(f9["indice_primario"])
    mn, mx = f9["chunking"]["min_words"], f9["chunking"]["max_words"]
    out = []
    for f in spec["fontes"]:
        meta, body = split_front_matter((CORPUS / "clean" / f"{f['id']}.md").read_text(encoding="utf-8"))
        n = 0
        for sec, txt in section_spans(f["id"], body, f["secoes"]):
            parts = chunk_section_strict(txt, sec["secao"], mx) if f.get("um_servico_por_chunk") else chunk_section(txt, sec["secao"], mn, mx)
            for title, x in parts:
                n += 1
                out.append({"id": f"{f['id']}#{n}", "fonte": f["id"], "titulo": title, "secao": sec["secao"], "url": meta["url"], "data_acesso": meta["data_acesso"],
                            "abrangencia": sec["abrangencia"], "no_indice": bool(sec.get("no_indice")) or sec["abrangencia"] not in primary, "n_palavras": words(x), "texto": x})
    return out


def write_chunks(chunks: list, path: Path) -> str:
    data = "".join(json.dumps(c, ensure_ascii=False, sort_keys=True) + "\n" for c in chunks)
    Path(path).write_text(data, encoding="utf-8")
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def load_chunks(cfg: dict | None = None) -> list:
    cfg = cfg or load_config()
    return [json.loads(l) for l in (ROOT / cfg["f9"]["chunks_file"]).read_text(encoding="utf-8").splitlines() if l.strip()]


if __name__ == "__main__":
    cfg = load_config(); cs = build_chunks(cfg); h = write_chunks(cs, ROOT / cfg["f9"]["chunks_file"])
    import collections
    print(len(cs), "chunks; sha256", h)
    by = collections.defaultdict(lambda: [0, 0, 0])
    for c in cs:
        r = by[c["fonte"]]; r[0] += 1; r[1] += c["n_palavras"]; r[2] += (not c["no_indice"])
    for k, (a, b, d) in by.items():
        print(f"{k:20s} chunks={a:3d} palavras={b:6d} no_indice={len([1 for c in cs if c['fonte']==k and c['no_indice']])} no_indice_fora={a-d}")
