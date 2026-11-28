"""Relatório do detector lexical sobre o conjunto a julgar (sem modelo): por fonte, mensagens com pelo menos um termo FORTE, só com termos FRACOS, sem termos, e termos mais frequentes.
Uso: `python -m src.judge.lexicon_report` (escreve experiments/judge/lexicon_report.md). Conta mensagens, não unidades."""
from collections import Counter

from src.common.config import ROOT
from src.judge import load_judge_config
from src.judge.dataset import read_items
from src.judge.lexicon import detect, load_lexicon


def report(items: list, lex: dict) -> dict:
    out = {}
    for src in sorted({r["source"] for r in items}):
        rows = [r for r in items if r["source"] == src]; forte = fraco_so = nenhum = 0; tf, tw = Counter(), Counter()
        for r in rows:
            d = detect(r["message"], lex)
            forte += d["forte"]; fraco_so += (d["fraco"] and not d["forte"]); nenhum += (not d["qualquer"])
            tf.update(d["termos_fortes"]); tw.update(d["termos_fracos"])
        out[src] = {"n": len(rows), "forte": forte, "so_fraco": fraco_so, "nenhum": nenhum, "termos_fortes": tf.most_common(), "termos_fracos": tw.most_common()}
    return out


def render(rep: dict) -> str:
    L = ["# Detector lexical: contagens por fonte (mensagens)", "", "| Fonte | n | com termo FORTE | só termos FRACOS | sem termos |", "|---|---|---|---|---|"]
    for s, d in rep.items():
        L.append(f"| {s} | {d['n']} | {d['forte']} | {d['so_fraco']} | {d['nenhum']} |")
    for s, d in rep.items():
        L += ["", f"## {s}: termos que mais disparam (nº de mensagens)", "", "- fortes: " + (", ".join(f"{k} ({v})" for k, v in d["termos_fortes"]) or "–"),
              "- fracos: " + (", ".join(f"{k} ({v})" for k, v in d["termos_fracos"]) or "–")]
    return "\n".join(L) + "\n"


def main():
    jcfg = load_judge_config(); text = render(report(read_items(jcfg["items_file"]), load_lexicon(jcfg["lexicon_file"])))
    (ROOT / jcfg["out_dir"] / "lexicon_report.md").write_text(text, encoding="utf-8"); print(text)


if __name__ == "__main__":
    main()
