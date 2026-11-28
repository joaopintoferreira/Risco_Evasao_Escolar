"""F6: obtenção do caminho real de um estudante do TREINO (árvore final da F3). Nunca devolve registos do hold-out.

Fundamentação: CLAUDE.md §7.4 (teste intocado), §15 (a interface escolhe estudantes UCI); docs/DECISIONS.md §3e (F8 usa a árvore final).
Usa só `train_indices` (via build_final_tree). Uma posição fora do treino é recusada.
"""
import numpy as np

from src.common.config import load_config
from src.explain.path import extract_path, record_id
from src.explain.tree import build_final_tree, verify_identity


class TrainPathProvider:
    def __init__(self, cfg: dict | None = None, df=None):
        self.cfg = cfg or load_config()
        self.ft = build_final_tree(self.cfg, df)
        verify_identity(self.ft, self.cfg)
        self._row = {int(p): i for i, p in enumerate(self.ft.train_pos)}

    def path_for(self, csv_position: int):
        if int(csv_position) not in self._row:
            raise ValueError("posição fora do conjunto de treino: o hold-out não é acessível por este fornecedor")
        i = self._row[int(csv_position)]
        return extract_path(self.ft, self.ft.X_train[i], record_id(csv_position), self.cfg["f3"]["eps"], self.cfg["bands"]["cuts"])
