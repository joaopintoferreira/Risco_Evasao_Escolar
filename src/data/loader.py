"""Loader do CSV da UCI 697 (F1).

Fundamentação: CLAUDE.md §4 (separador ';', BOM, tabulação no nome de coluna), §7.3 (hash), §11.
Transformações aplicadas: (1) strip() nos nomes das colunas; (2) nenhuma outra. `Nacionality` mantém a grafia original.
"""
import pandas as pd

from src.common.config import ROOT, verify_csv_hash


def load_raw(cfg: dict) -> pd.DataFrame:
    """Lê o CSV, confere o hash e as dimensões esperadas. Não altera valores."""
    verify_csv_hash(cfg)
    d = cfg["data"]
    df = pd.read_csv(ROOT / cfg["paths"]["raw_csv"], sep=d["separator"], encoding=d["encoding"])
    df.columns = [c.strip() for c in df.columns]
    if df.shape != (d["expected_rows"], d["expected_columns"]):
        raise ValueError(f"Dimensão inesperada: {df.shape}")
    if d["target_column"] not in df.columns:
        raise ValueError("Coluna alvo ausente")
    return df


def binary_target(df: pd.DataFrame, cfg: dict) -> pd.Series:
    """D2: Dropout = 1; Graduate e Enrolled = 0."""
    d = cfg["data"]
    return (df[d["target_column"]] == d["positive_label"]).astype(int)


def enrolled_mask(df: pd.DataFrame, cfg: dict) -> pd.Series:
    """D2 (sensibilidade): True para as linhas a manter ao excluir Enrolled."""
    return df[cfg["data"]["target_column"]] != "Enrolled"
