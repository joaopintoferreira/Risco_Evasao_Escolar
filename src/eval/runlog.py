"""F7: log JSONL incremental com retoma. Uma linha por geração; escrita com flush+fsync; integridade por hash da linha.

Fundamentação: CLAUDE.md §7.10, §14 (Colab: sessão efêmera, logs incrementais e retomáveis); docs/DECISIONS.md §3z.
Regras: chave determinística por geração; só `status == "ok"` conta como concluído (erros são repetidos na retoma); nunca duplica um
registo concluído; uma última linha incompleta (interrupção a meio da escrita) é reportada e removida; qualquer outra linha inválida
levanta erro. O log nunca aceita texto com padrão de segredo.
"""
import hashlib
import json
import os
from pathlib import Path

from src.llm.hf_backend import SECRET_RE

SCHEMA = "f7-log-1"
REQUIRED = ("schema", "key", "status", "experiment_id", "condition", "question_id", "prompt_sha256", "record_sha256")


class LogIntegrityError(ValueError):
    pass


class DuplicateRecordError(ValueError):
    pass


class SecretInLogError(ValueError):
    pass


def make_key(experiment_id: str, condition: str, question_id: str, config_fingerprint: str, prompt_sha256: str, tag: str = "") -> str:
    """Chave da geração: identificador + condição + pergunta + configuração + prompt (+ etiqueta de repetição)."""
    raw = json.dumps([experiment_id, condition, question_id, config_fingerprint, prompt_sha256, tag], ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def fingerprint(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _body_hash(rec: dict) -> str:
    return fingerprint({k: v for k, v in rec.items() if k != "record_sha256"})


class RunLog:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.repaired: str | None = None
        self.records: list = []
        self._ok: set = set()
        self._load()

    def _load(self):
        if not self.path.exists():
            return
        data = self.path.read_bytes()
        if data and not data.endswith(b"\n"):  # interrupção a meio da escrita: remover só a última linha incompleta
            cut = data.rfind(b"\n") + 1
            self.repaired = f"linha final incompleta removida ({len(data) - cut} bytes)"
            self.path.write_bytes(data[:cut]); data = data[:cut]
        for n, line in enumerate(data.decode("utf-8").splitlines(), 1):
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                raise LogIntegrityError(f"{self.path.name}: linha {n} não é JSON válido") from None
            missing = [k for k in REQUIRED if k not in rec]
            if missing or rec["schema"] != SCHEMA:
                raise LogIntegrityError(f"{self.path.name}: linha {n} com campos em falta ou esquema inesperado: {missing}")
            if rec["record_sha256"] != _body_hash(rec):
                raise LogIntegrityError(f"{self.path.name}: linha {n} com hash de integridade inválido")
            if rec["status"] == "ok":
                if rec["key"] in self._ok:
                    raise LogIntegrityError(f"{self.path.name}: linha {n} duplica um registo concluído")
                self._ok.add(rec["key"])
            self.records.append(rec)

    def done(self, key: str) -> bool:
        return key in self._ok

    def append(self, rec: dict) -> dict:
        rec = {**rec, "schema": SCHEMA}
        if rec.get("status") not in ("ok", "error"):
            raise LogIntegrityError("status deve ser 'ok' ou 'error'")
        if rec["status"] == "ok" and rec["key"] in self._ok:
            raise DuplicateRecordError(f"geração já concluída: {rec['key'][:12]}")
        rec["record_sha256"] = _body_hash(rec)
        line = json.dumps(rec, ensure_ascii=False, sort_keys=True)
        if SECRET_RE.search(line):
            raise SecretInLogError("padrão de segredo detetado no registo; nada foi escrito")
        for k in REQUIRED:
            if k not in rec:
                raise LogIntegrityError(f"campo obrigatório em falta: {k}")
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(line + "\n"); f.flush(); os.fsync(f.fileno())
        self.records.append(rec)
        if rec["status"] == "ok":
            self._ok.add(rec["key"])
        return rec

    def ok_records(self) -> list:
        return [r for r in self.records if r["status"] == "ok"]
