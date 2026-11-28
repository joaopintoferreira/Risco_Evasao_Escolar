import pytest

from src.common.config import load_config
from src.data.loader import binary_target, enrolled_mask, load_raw


@pytest.fixture(scope="module")
def cfg():
    return load_config()


@pytest.fixture(scope="module")
def df(cfg):
    return load_raw(cfg)


def test_shape_and_clean_columns(df):
    assert df.shape == (4424, 37)
    assert all(c == c.strip() for c in df.columns)  # sem tabulação no fim
    assert "Daytime/evening attendance" in df.columns
    assert "Nacionality" in df.columns  # grafia original preservada


def test_no_nulls_no_duplicates(df):
    assert df.isna().sum().sum() == 0
    assert df.duplicated().sum() == 0


def test_class_counts_match_claude_md_section_4(df):
    c = df["Target"].value_counts()
    assert (c["Graduate"], c["Dropout"], c["Enrolled"]) == (2209, 1421, 794)


def test_binary_target_d2(df, cfg):
    y = binary_target(df, cfg)
    assert y.sum() == 1421 and len(y) - y.sum() == 3003  # Enrolled conta como 0


def test_enrolled_mask_sensitivity(df, cfg):
    assert enrolled_mask(df, cfg).sum() == 4424 - 794


def test_load_raw_rejects_wrong_hash(cfg, tmp_path):
    bad = tmp_path / "SHA256.txt"
    bad.write_text("0" * 64 + "  x\n")
    cfg2 = {**cfg, "paths": {**cfg["paths"], "sha256_file": str(bad)}}  # caminho absoluto
    with pytest.raises(ValueError, match="Hash do CSV diverge"):
        load_raw(cfg2)
