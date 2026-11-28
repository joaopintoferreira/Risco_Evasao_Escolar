"""F12: dicionário das variáveis (M2/S2) e tabela de comportamentos. Fundamentação: Transc. 05:55, 13:49, 15:17; docs/DECISIONS.md §3q, §3s, §3u."""
import hashlib

import yaml

from src.common.config import ROOT, load_config
from src.eval import f12_reference as R
from src.prompting.behaviors import BAND_KEYS, DIMENSION_KEYS

CFG = load_config()


def test_dictionary_covers_exactly_the_nine_m2_attributes_and_marks_sources():
    text = R.build_dictionary(CFG)
    from src.service.provider import TrainPathProvider
    cols = list(TrainPathProvider(CFG).ft.columns)
    assert len(cols) == 9 and all(f"`{c}`" in text for c in cols)
    head = text.split("## Variáveis do conjunto de dados fora do modelo")[0]
    assert "Gender" not in head and "Marital status" not in head                                   # protegidos fora da tabela do modelo
    assert "Sexo e estado civil não entram no modelo M2" in text
    for must in ("1 = sim; 0 = não", "[R:", "[V]", "[?]", "escala da nota não definida no artigo", "0 a 18,875"):
        assert must in text
    tail = text.split("## Variáveis do conjunto de dados fora do modelo")[1]
    assert "1 = masculino; 0 = feminino" in tail and "5 = união de fato; 6 = separado legalmente" in tail and "**não** (protegido)" in tail
    assert "hold-out" in text and "n = 3539" in text                                              # só o treino


def test_binary_codes_agree_with_catalog():
    cat = {f["nome"]: f for f in yaml.safe_load((ROOT / "catalog/feature_catalog.yaml").read_text(encoding="utf-8"))["features"]}
    for n in ("Debtor", "Tuition fees up to date", "Scholarship holder"):
        assert cat[n]["codificacao_01"] == R.BINARY_SCALE and cat[n]["flag_01_confirmada"]


def test_behavior_table_is_extracted_verbatim_and_file_untouched():
    text = R.build_behavior_table(CFG)
    raw = yaml.safe_load((ROOT / "prompts/behaviors.yaml").read_text(encoding="utf-8"))
    for d in DIMENSION_KEYS:
        assert raw["dimensao"][d] in text and f"`dimensao.{d}`" in text
    for b in BAND_KEYS:
        assert raw["faixa"][b] in text and f"`faixa.{b}`" in text
    assert text.count("`dimensao.") >= 4 + 12 and "Lacunas de literatura [?]" in text and "[28]" in text
    assert hashlib.sha256((ROOT / "prompts/behaviors.yaml").read_bytes()).hexdigest() == "1c3e80f84686a0e618fd6baf30ab544989cd1a02ed326c47d0661d84ad9436ac"


def test_generated_reports_match_the_script():
    assert (ROOT / R.DICT_FILE).read_text(encoding="utf-8") == R.build_dictionary(CFG)
    assert (ROOT / R.BEHAV_FILE).read_text(encoding="utf-8") == R.build_behavior_table(CFG)
