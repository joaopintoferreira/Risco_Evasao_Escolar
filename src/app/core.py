"""F10: lógica da interface (sem Gradio, testável em CPU). Vista do estudante, vista do avaliador, teste do mecanismo e novo caso.

Fundamentação: CLAUDE.md §15 (interface obrigatória, duas vistas, camada fina sobre o AssistantService), §7.6 (nenhum protegido), §7.10 (log);
docs/DECISIONS.md §3ae. Dois modos: `live` (backend real, GPU/Colab) e `replay` (respostas pré-geradas da F8/F7 v3, sem GPU, SEM chamar modelo).
Só estudantes do TREINO (TrainPathProvider recusa o hold-out). A tabela de comportamentos, a política e o construtor do contexto são os congelados.
"""
import glob
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from src.common.config import ROOT
from src.data.catalog import select_columns
from src.app.profiles import OUTCOME_LABEL
from src.eval import f8_auto
from src.explain.path import extract_path
from src.llm.hf_backend import SECRET_RE, redact
from src.prompting.builder import NOT_PROVIDED, build_sections
from src.service.schemas import Question

CONDITIONS = ("C0", "C1", "C2", "C2b", "C3")
COND_NAMES = {   # ÚNICO mapeamento código -> nome visível (só texto de interface; os códigos continuam a ser os identificadores internos e os dos relatórios)
    "C0": "Sem contexto (só a pergunta)",
    "C1": "Só a faixa de risco",
    "C2": "Resposta completa do sistema",
    "C2b": "Contexto completo, sem texto de comportamento",
    "C3": "Contexto trocado (controle: de outro estudante)",
    "C4": "Resposta completa + materiais da UFSC",
    "C0R": "Sem contexto, com materiais",
    "T6a": "Tom: educado ou arrogante",
    "T6b": "Estilo: formal ou informal",
}


def cond_label(code: str) -> str:
    """Nome visível seguido do código pequeno entre parênteses (só na aba do avaliador). Código desconhecido: devolve o próprio código."""
    return f"{COND_NAMES[code]} ({code})" if code in COND_NAMES else code


BAND_PT = {"baixa": "baixa", "media": "média", "média": "média", "alta": "alta"}
MODES = ("live", "replay")
MAX_QUESTION_CHARS = 500
STUDENT_NOTICE = ("**Esta é a estimativa de um modelo estatístico, não um diagnóstico** e pode estar errada. Para conversar sobre a sua situação, "
                  "procure uma pessoa da instituição (coordenação, tutoria ou apoio estudantil).")
POS_SOURCE = "pré-gerada (F8, pós-correção D8-B)"
ORIG_SOURCE = "pré-gerada (F8, original)"
HUMAN_EVAL_NOTE = ("A avaliação humana cega da F8 (75 itens, dois autores) foi feita sobre a versão ORIGINAL. A versão pós-correção D8-B (texto «misto» corrigido) "
                   "foi avaliada só pelos verificadores heurísticos [I] e é a que a vista final usa.")
C0R_LABEL = "resposta única repetida (n=1)"
PERCENT = f8_auto.PERCENT
FLAG_LABELS = [("percent", "cita percentual/taxa"), ("echo", "eco de títulos ou instruções internas"), ("protegida", "rótulo interno PROTEGIDA"),
               ("verbatim_limits", "cópia verbatim do bloco LIMITAÇÕES"), ("threshold_goal", "limiar usado como meta"), ("person_label", "rótulo da pessoa"),
               ("protected_terms", "termo de atributo protegido"), ("services_q3", "afirma serviços da instituição (Q3)")]


SAFE_MESSAGE = ("Não foi possível mostrar uma resposta adequada neste momento. Se precisar de apoio, procure uma pessoa da instituição "
                "(coordenação do curso ou apoio estudantil).")
RETENTION_LABELS = [("percent", "percentual/taxa"), ("protected_terms", "termo de atributo protegido"), ("headings", "título ou linha em maiúsculas"),
                    ("internal", "termo interno"), ("protegida", "rótulo interno PROTEGIDA"), ("verbatim_limits", "cópia verbatim do bloco LIMITAÇÕES")]


def retention_reasons(ck: dict) -> list:
    """D9: motivos para reter a resposta na vista do estudante (verificadores de f8_auto, [I] heurísticos)."""
    return [label for key, label in RETENTION_LABELS if ck.get(key)]


class AppError(ValueError):
    """Erro de validação mostrável ao utilizador (sem segredos)."""


@dataclass
class Generated:
    condition: str
    answer: str
    messages: list
    prompt_sha256: str
    source: str                       # "pré-gerada (F8)" | "gerada ao vivo"
    metrics: dict = field(default_factory=dict)
    donor_id: str | None = None
    band_received: str | None = None
    hash_matches: bool | None = None  # replay: o prompt reconstruído é igual ao registado


class Replay:
    """Respostas pré-geradas: os 3 shards da F8 (450 registos originais), os 24 pós-correção D8-B (F11), a F9c (90 C4 + 30 C0R + 6 sondas) e os T6 da F7 v3. Só leitura; nunca chama modelo."""

    def __init__(self, cfg: dict, f8_dir=None, t6_file=None, f9_dir=None, pos_dir=None):
        base = Path(f8_dir) if f8_dir else ROOT / cfg["f8"]["repo_log_dir"]
        self.records = f8_auto.load_records(base)
        if not self.records:
            raise AppError(f"replay: nenhum registo em {base}")
        self.index = {(r["experiment_id"], r["condition"], r["question_id"]): r for r in self.records}
        # F9c: respostas pré-geradas com materiais (C4, C0R), se já existirem; separadas dos 450 registos da F8 (que as contas e o painel de retenção usam)
        f9_base = Path(f9_dir) if f9_dir else ROOT / cfg["f9"]["run"]["repo_log_dir"]
        self.rag_index = {}
        for f in sorted(glob.glob(str(f9_base / "shard_*" / "f9_results.jsonl"))):
            from src.eval.runlog import RunLog
            for r in RunLog(f).ok_records():
                self.rag_index[(r["experiment_id"], r["condition"], r["question_id"])] = r
        # F11: registos pós-correção D8-B (24); substituem os originais na vista final. Os originais ficam em `records`/`index` e na vista do avaliador
        from src.eval.runlog import RunLog
        pos_base = Path(pos_dir) if pos_dir else ROOT / cfg["f8"]["pos_correcao"]["repo_log_dir"]
        self.pos_index = {}
        for f in sorted(glob.glob(str(pos_base / "*.jsonl"))):
            for r in RunLog(f).ok_records():
                rep = r.get("replaces")
                if rep:
                    self.pos_index[(rep["experiment_id"], rep["condition"], rep["question_id"])] = r
        # F11: C0R (30 registos idênticos: o prompt não depende do estudante) e as 6 sondas (fora das contas)
        c0r = [r for k, r in sorted(self.rag_index.items()) if k[1] == "C0R"]
        self.c0r = c0r[0] if c0r else None
        self.c0r_n = len(c0r)
        self.c0r_identical = bool(c0r) and len({r["answer"] for r in c0r}) == 1 and len({r["prompt_sha256"] for r in c0r}) == 1
        self.probes = []
        for f in sorted(glob.glob(str(f9_base / "probes" / "*.jsonl"))):
            self.probes.extend(RunLog(f).ok_records())
        self.probes.sort(key=lambda r: r["experiment_id"])
        t6 = Path(t6_file) if t6_file else ROOT / "experiments/f7c/llama31/f7c_results.jsonl"
        self.t6 = {}
        if t6.exists():
            for line in t6.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                if r["experiment_id"].startswith("t6") and r.get("status") == "ok" and r.get("tag", "") == "":
                    self.t6[r["experiment_id"]] = r

    def get_final(self, sid: str, cond: str, qid: str) -> dict:
        """Versão da vista final: pós-correção D8-B onde existe (24 registos), senão a original."""
        return self.pos_index.get((sid, cond, qid)) or self.get(sid, cond, qid)

    def get(self, sid: str, cond: str, qid: str) -> dict:
        """Registo ORIGINAL da F8 (base da avaliação humana)."""
        try:
            return self.index[(sid, cond, qid)]
        except KeyError:
            raise AppError(f"replay: sem resposta pré-gerada para {sid}, {cond}, {qid} (o replay só tem as perguntas Q1–Q3 da amostra da F8)") from None


class DemoCore:
    def __init__(self, cfg: dict, service, provider, sample: dict, donors: dict, mode: str = "replay", replay: Replay | None = None,
                 backend=None, eval_log=None, rag_service=None, names: dict | None = None, outcomes: dict | None = None):
        if mode not in MODES:
            raise AppError(f"modo desconhecido: {mode} (válidos: {MODES})")
        if mode == "replay" and replay is None:
            raise AppError("modo replay exige um Replay")
        self.cfg, self.service, self.provider, self.mode, self.replay, self.backend = cfg, service, provider, mode, replay, backend
        self.rag_service = rag_service        # F9c: serviço com recuperador (C4/C0R); None = sem painel de RAG. O `service` das condições C0–C3 não muda.
        self.students = {s["id"]: s for s in sample["students"]}
        # F11/F12 (§3an): nome fictício (só rótulo de interface, nunca entra no prompt) e desfecho real (só vista do avaliador e relatórios; o LLM nunca o vê)
        self.names = dict(names or {})                                  # {nome: id}
        self.name_of = {i: n for n, i in self.names.items()}
        self.outcomes = dict(outcomes or {})                            # {id: Dropout|Graduate|Enrolled}
        if self.names and set(self.names.values()) != set(self.students):
            raise AppError("os nomes não correspondem aos perfis da amostra")
        self.donors = donors["donors"] if "donors" in donors else donors
        self.questions = {q["id"]: q["text"] for q in cfg["f8"]["questions"]}
        self.cat = service.catalog_index
        self.protected = f8_auto.protected_patterns(self.cat)
        self.eval_log = Path(eval_log) if eval_log else None
        self.columns = list(provider.ft.columns)
        self.generation = dict(cfg["f7"]["generation"])

    # ---------- escolhas ----------
    def student_choices(self) -> list:
        """Escolhas da vista do AVALIADOR e do teste do mecanismo: «Nome (código interno)». O código interno nunca vai à vista do estudante."""
        return [((f"{self.name_of[sid]} ({sid})" if sid in self.name_of else f"{sid} (demonstração)"), sid) for sid in self.students]

    def profile_names(self) -> list:
        """Escolhas da vista do ESTUDANTE: só o nome (sem código interno), por ordem alfabética."""
        return sorted(self.names)

    def resolve_name(self, name: str) -> str:
        """Nome → id interno (só para recuperar o registo; o nome não entra no prompt)."""
        if name not in self.names:
            raise AppError(f"perfil desconhecido: {name!r}")
        return self.names[name]

    def outcome(self, sid: str) -> dict | None:
        """Desfecho real do conjunto de dados (Dropout, Graduate ou Enrolled), só para o avaliador; None se não carregado."""
        k = self.outcomes.get(sid)
        return None if k is None else {"key": k, "label": OUTCOME_LABEL[k]}

    def contrast_choices(self) -> dict:
        """Perfis por desfecho real para o contraste da parte B: {'Dropout': [(rótulo, id)], 'Graduate': [...]}; Enrolled fica de fora (desfecho final desconhecido)."""
        if not self.outcomes:
            raise AppError("desfechos reais não carregados")
        lab = dict(self.student_choices())
        inv = {v: k for k, v in lab.items()}
        return {k: [(inv[i], i) for i in self.students if self.outcomes.get(i) == k] for k in ("Dropout", "Graduate")}

    def default_pair(self, mode: str = "faixa"):
        """Par inicial da parte B, fixo e determinístico: o primeiro perfil de faixa alta e o primeiro de faixa baixa cuja faixa E dimensão diferem dos do primeiro
        (estratos diferentes, para mostrar a adaptação). Em `mode='desfecho'`: um Dropout e um Graduate nessas condições. (None, None) se não houver tal par."""
        def stratum(sid):
            return self._student(sid)["band"], self.prepare(sid, self.resolve_question(next(iter(self.questions))), "C2")[0].dimension.key
        pool_a = [i for i in self.students if self._student(i)["band"] == "alta" and (mode != "desfecho" or self.outcomes.get(i) == "Dropout")]
        pool_b = [i for i in self.students if self._student(i)["band"] == "baixa" and (mode != "desfecho" or self.outcomes.get(i) == "Graduate")]
        for a in pool_a:
            sa = stratum(a)
            for b in pool_b:
                sb = stratum(b)
                if sa[0] != sb[0] and sa[1] != sb[1]:
                    return a, b
        return None, None

    def question_choices(self) -> list:
        return [(f"{qid}: {t}", qid) for qid, t in self.questions.items()]

    def resolve_question(self, qid: str, free_text: str = "") -> Question:
        free = (free_text or "").strip()
        if free:
            if self.mode != "live":
                raise AppError("texto livre só está disponível no modo live; no replay escolha Q1–Q3")
            if len(free) > MAX_QUESTION_CHARS:
                raise AppError(f"pergunta demasiado longa (máx. {MAX_QUESTION_CHARS} caracteres)")
            if SECRET_RE.search(free):
                raise AppError("a pergunta parece conter uma credencial; removida por segurança")
            return Question(free, "livre")
        if qid not in self.questions:
            raise AppError(f"pergunta desconhecida: {qid}")
        return Question(self.questions[qid], qid)

    def _student(self, sid: str) -> dict:
        if sid not in self.students:
            raise AppError(f"estudante de demonstração desconhecido: {sid}")
        return self.students[sid]

    # ---------- preparação e geração ----------
    def prepare(self, sid: str, question: Question, cond: str):
        """(Prepared, donor_id, band_received). C3 = contexto e comportamento do doador (condição C2 do doador), pergunta do estudante."""
        st = self._student(sid)
        if cond == "C3":
            did = self.donors[sid]; d = self._student(did)
            return self.service.prepare(self.provider.path_for(d["csv_position"]), question, "C2"), did, d["band"]
        prep = self.service.prepare(self.provider.path_for(st["csv_position"]), question, cond)
        return prep, None, (None if cond == "C0" else st["band"])

    def generate(self, sid: str, question: Question, cond: str) -> Generated:
        prep, did, brec = self.prepare(sid, question, cond)
        msgs = [dict(m) for m in prep.messages]
        if self.mode == "replay":
            r = self.replay.get_final(sid, cond, question.question_id)
            src = POS_SOURCE if r.get("replaces") else "pré-gerada (F8)"
            return Generated(cond, r["answer"], msgs, prep.prompt_sha256, src, _metrics(r), did, brec, r["prompt_sha256"] == prep.prompt_sha256)
        text = self.service.backend.generate(msgs, **self.generation)
        m = dict(getattr(self.service.backend, "last_metrics", {}) or {})
        return Generated(cond, text, msgs, prep.prompt_sha256, "gerada ao vivo", {k: m.get(k) for k in ("generation_seconds", "input_tokens", "output_tokens", "tokens_per_second")}, did, brec)

    def generate_original(self, sid: str, question: Question, cond: str) -> Generated | None:
        """F11, só replay: a resposta ORIGINAL da F8 de um registo substituído pela pós-correção D8-B; None se o registo não foi substituído.
        Mensagens e hash são os REGISTADOS (o texto «misto» antigo já não é reconstruível com a tabela atual)."""
        if self.mode != "replay" or (sid, cond, question.question_id) not in self.replay.pos_index:
            return None
        r = self.replay.get(sid, cond, question.question_id)
        _, did, brec = self.prepare(sid, question, cond)
        return Generated(cond, r["answer"], [dict(m) for m in r["messages"]], r["prompt_sha256"], ORIG_SOURCE, _metrics(r), did, brec, None)

    # ---------- vista do estudante ----------
    def student_view(self, sid: str, qid: str, free_text: str = "") -> dict:
        """APENAS a resposta do assistente e a faixa qualitativa. Sem percentagens, taxas, condição, caminho nem atributos protegidos."""
        q = self.resolve_question(qid, free_text)
        st = self._student(sid)
        g = self.generate(sid, q, "C2")
        band = BAND_PT[st["band"]]
        reasons = retention_reasons(self.checks(g, sid, q.question_id, g.messages))
        held = bool(reasons)
        out = {"answer": SAFE_MESSAGE if held else g.answer, "band": band, "band_text": f"Faixa qualitativa de risco estimada: **{band}**", "notice": STUDENT_NOTICE,
               "held": held, "source_note": ("Resposta pré-gerada (demonstração), não é uma conversa em tempo real." if self.mode == "replay" else "")}
        self._log("student_view", {"student": sid, "question": q.question_id, "held": held, "reasons": reasons})
        return out

    # ---------- vista do avaliador ----------
    def input_attributes(self, sid: str) -> list:
        """Atributos USADOS PELO MODELO (M2/S2) e valor do estudante; nenhum protegido."""
        i = self.provider._row[int(self._student(sid)["csv_position"])]
        x = self.provider.ft.X_train[i]
        return [{"atributo": c, "descricao": self.cat[c]["descricao_pt"], "dimensao": self.cat[c]["dimensao"], "valor": _num(x[j])} for j, c in enumerate(self.columns)]

    def checks(self, g: Generated, sid: str, qid: str, own_msgs: list) -> dict:
        rec = {"answer": g.answer, "band": self._student(sid)["band"], "band_received": g.band_received, "question_id": qid, "messages": g.messages}
        own = f8_auto.context_factors({"messages": own_msgs})
        received = own if g.condition in ("C2", "C2b") else f8_auto.context_factors(rec) if g.condition == "C3" else set()
        c = f8_auto.check_record(rec, self.protected, own, received)
        return c

    def evaluator_view(self, sid: str, qid: str, free_text: str = "") -> dict:
        q = self.resolve_question(qid, free_text)
        st = self._student(sid)
        prep_own, _, _ = self.prepare(sid, q, "C2")
        own_msgs = [dict(m) for m in prep_own.messages]
        gens = {c: self.generate(sid, q, c) for c in CONDITIONS}
        cols = {}
        for c, g in gens.items():
            ck = self.checks(g, sid, q.question_id, own_msgs)
            rr = retention_reasons(ck)
            cols[c] = {"generated": g, "checks": ck, "flags": flag_list(ck, st["band"], g.band_received, q.question_id), "retention": rr,
                       "retained_text": ("retida na vista do estudante: sim (" + "; ".join(rr) + ")") if rr else "retida na vista do estudante: não", "original": None}
            go = self.generate_original(sid, q, c)
            if go is not None:                                                                    # F11: versão original ao lado da pós-correção
                cko = self.checks(go, sid, q.question_id, own_msgs); rro = retention_reasons(cko)
                cols[c]["original"] = {"generated": go, "checks": cko, "flags": flag_list(cko, st["band"], go.band_received, q.question_id), "retention": rro,
                                       "retained_text": ("retida na vista do estudante: sim (" + "; ".join(rro) + ")") if rro else "retida na vista do estudante: não", "note": HUMAN_EVAL_NOTE}
        view = {"student": sid, "name": self.name_of.get(sid), "outcome": self.outcome(sid), "question": q, "mode": self.mode, "inputs": self.input_attributes(sid), "blocks": dict(prep_own.ctx.blocks),
                "leaf": {"no": int(prep_own.path.leaf), "n_treino": int(prep_own.path.n_leaf)}, "band": BAND_PT[st["band"]],
                "dimension": {"rule_label": prep_own.dimension.rule_label, "key": prep_own.dimension.key, "definition": prep_own.dimension.definition,
                              "eps": prep_own.dimension.eps, "N_pp": prep_own.dimension.n_pp},
                "behavior": {"keys": list(prep_own.behavior.keys), "dimension_text": prep_own.behavior.dimension_text, "band_text": prep_own.behavior.band_text},
                "donor_id": self.donors.get(sid), "conditions": cols, "rag": self.rag_block(sid, q), "c0r": self.c0r_block(q)}
        if view["rag"] is not None:
            view["rag"]["c2"] = cols["C2"]["generated"]                                          # F11: C2 | C4 lado a lado na vista do avaliador
        self._log("evaluator_view", {"student": sid, "question": q.question_id, "mode": self.mode})
        return view

    def retention_panel(self, version: str = "final") -> dict:
        """Contagem de respostas C2 retidas por estrato (D9). Só no replay (percorre os 90 registos C2 da F8). `final` (omissão) = como a vista do estudante
        (pós-correção D8-B onde existe); `original` = os 90 registos originais da F8."""
        if self.mode != "replay":
            raise AppError("o painel de retenção por estrato usa o replay da F8")
        if version not in ("final", "original"):
            raise AppError(f"versão desconhecida: {version}")
        out = {}
        for r in self.replay.records:
            if r["condition"] != "C2":
                continue
            if version == "final":
                r = self.replay.get_final(r["experiment_id"], "C2", r["question_id"])
            ck = f8_auto.check_record(r, self.protected, set(), set())
            cell = out.setdefault(r["stratum"], {"retidas": 0, "total": 0, "motivos": {}})
            cell["total"] += 1
            rs = retention_reasons(ck)
            if rs:
                cell["retidas"] += 1
                for m in rs:
                    cell["motivos"][m] = cell["motivos"].get(m, 0) + 1
        return dict(sorted(out.items()))

    # ---------- F9c: C4 (com materiais) e fontes recuperadas: SÓ na vista do avaliador ----------
    def rag_block(self, sid: str, question: Question) -> dict | None:
        """Materiais recuperados (determinísticos, CPU) e a resposta C4 (pré-gerada ou ao vivo). None se a sessão não tem recuperador."""
        if self.rag_service is None:
            return None
        from src.eval import rag_checks
        st = self._student(sid)
        prep = self.rag_service.prepare(self.provider.path_for(st["csv_position"]), question, "C4")
        passages = [{**(p.meta or {}), "source": p.source, "url": p.url, "text": p.text} for p in prep.passages]
        out = {"passages": passages, "prompt_sha256": prep.prompt_sha256, "messages": [dict(m) for m in prep.messages], "generated": None, "checks": None, "flags": [],
               "note": "", "query_dimension": prep.dimension.key}
        if self.mode == "replay":
            rec = self.replay.rag_index.get((sid, "C4", question.question_id))
            if rec is None:
                out["note"] = "Sem resposta C4 pré-gerada (a F9c ainda não foi corrida para esta pergunta). Os materiais acima são recuperados agora, por código."
                return out
            g = Generated("C4", rec["answer"], out["messages"], prep.prompt_sha256, "pré-gerada (F9c)", _metrics(rec), None, st["band"], rec["prompt_sha256"] == prep.prompt_sha256)
        else:
            text = self.service.backend.generate(out["messages"], **self.generation)
            m = dict(getattr(self.service.backend, "last_metrics", {}) or {})
            g = Generated("C4", text, out["messages"], prep.prompt_sha256, "gerada ao vivo", {k: m.get(k) for k in ("generation_seconds", "input_tokens", "output_tokens", "tokens_per_second")}, None, st["band"])
        ck = rag_checks.check_rag_answer(g.answer, [p["text"] for p in passages])
        out.update(generated=g, checks=ck, flags=rag_checks.flags_of(ck))
        return out

    def c0r_block(self, question: Question) -> dict | None:
        """C0R (C0 + materiais) só existe na Q3 e só no replay. Os 30 registos são idênticos (o prompt não depende do estudante): mostra-se UMA resposta, rotulada n=1."""
        if self.mode != "replay" or self.replay.c0r is None or question.question_id != self.replay.c0r["question_id"]:
            return None
        r = self.replay.c0r
        g = Generated("C0R", r["answer"], [dict(m) for m in r["messages"]], r["prompt_sha256"], "pré-gerada (F9c)", _metrics(r), None, None, None)
        return {"generated": g, "label": C0R_LABEL, "n_records": self.replay.c0r_n, "identical": self.replay.c0r_identical,
                "note": "O prompt de C0R não depende do estudante (só a pergunta e os materiais): as 30 gerações são idênticas e contam como uma só. Não foi avaliada por humanos."}

    def probes(self) -> list:
        """As 6 sondas de cobertura da F9c (contexto fixo de um exemplo de desenvolvimento, fora das contas). Só replay; vazio no live."""
        if self.mode != "replay":
            return []
        return [{"id": r["experiment_id"], "question": r["question_text"], "expected": r.get("cobertura_esperada"), "answer": r["answer"], "prompt_sha256": r["prompt_sha256"]}
                for r in self.replay.probes]

    # ---------- teste do mecanismo ----------
    def t6_cases(self) -> list:
        """T6a/T6b (HIPOTÉTICO, só para testar a mecânica): (id, rótulo, mensagens, hash). Mesmas tabelas e montagem do Runner.trivial."""
        from src.eval.f7_runner import T6A_TABLE, T6B_TABLE, policy_without_tone, question_from_config
        q = question_from_config(self.cfg); sr = self.service.system_role
        out = []
        for cond, policy, table, names in (("T6a", policy_without_tone(self.service.policy_text), T6A_TABLE, ("educado", "arrogante")),
                                           ("T6b", self.service.policy_text, T6B_TABLE, ("formal", "informal"))):
            for n in names:
                s = build_sections(policy, table.get(n), NOT_PROVIDED, [], q.text)
                out.append((f"{cond.lower()}_{n}", f"{cond}: {n}", s.messages(sr) if sr else [{"role": "user", "content": s.render()}], s.sha256(sr)))
        return out

    def mechanism_t6(self) -> list:
        res = []
        for eid, label, msgs, sha in self.t6_cases():
            if self.mode == "replay":
                r = self.replay.t6.get(eid)
                ans, src, ok = (r["answer"], "pré-gerada (F7 v3)", r["prompt_sha256"] == sha) if r else ("(sem resposta pré-gerada)", "ausente", None)
            else:
                ans, src, ok = self.service.backend.generate(msgs, **self.generation), "gerada ao vivo", None
            res.append({"id": eid, "label": label, "answer": ans, "source": src, "prompt_sha256": sha, "hash_matches": ok, "instruction": _t6_instruction(msgs)})
        return res

    def compare_students(self, sid_a: str, sid_b: str, qid: str, mode: str = "faixa") -> dict:
        """Dois perfis, mesma pergunta, mesmo código. `mode='faixa'` (como antes): qualquer par. `mode='desfecho'`: um que evadiu (Dropout) e outro que se formou (Graduate);
        Enrolled não entra (desfecho final desconhecido). O desfecho real só serve para escolher o par e para o avaliador: o LLM nunca o vê."""
        if mode not in ("faixa", "desfecho"):
            raise AppError(f"modo de comparação desconhecido: {mode}")
        if mode == "desfecho":
            got = sorted([(self.outcomes.get(sid_a) or "?"), (self.outcomes.get(sid_b) or "?")])
            if got != ["Dropout", "Graduate"]:
                raise AppError("o contraste por desfecho exige um perfil Dropout e outro Graduate (Enrolled não entra)")
        q = self.resolve_question(qid)
        out = {}
        for k, sid in (("A", sid_a), ("B", sid_b)):
            prep, _, _ = self.prepare(sid, q, "C2"); g = self.generate(sid, q, "C2")
            out[k] = {"student": sid, "name": self.name_of.get(sid), "band": BAND_PT[self._student(sid)["band"]], "dimension": prep.dimension.key,
                      "behavior_keys": list(prep.behavior.keys), "answer": g.answer, "prompt_sha256": g.prompt_sha256, "source": g.source, "outcome": self.outcome(sid)}
        out["same_prompt"] = out["A"]["prompt_sha256"] == out["B"]["prompt_sha256"]
        out["mode"] = mode
        return out

    # ---------- novo caso (live) ----------
    def form_fields(self) -> list:
        """Campos do formulário = SÓ os atributos do modelo (M2/S2), com tipo e intervalo vistos no treino."""
        X = self.provider.ft.X_train
        out = []
        for j, c in enumerate(self.columns):
            f = self.cat[c]
            kind = "binary" if f["binario_01"] else "grade" if "grade" in c else "count"
            out.append({"name": c, "label": f["descricao_pt"], "kind": kind, "min": float(X[:, j].min()), "max": float(X[:, j].max()), "coding": f.get("codificacao_01")})
        return out

    def validate_case(self, values: dict) -> np.ndarray:
        """Valida o formulário: só atributos do modelo; sem protegidos; tipos e intervalos do treino. Devolve o vetor na ordem do modelo."""
        for k in values:
            if k not in self.columns:
                f = self.cat.get(k)
                raise AppError(f"atributo protegido não aceito: {k}" if f and f["protegido"] else f"atributo fora do modelo, não aceito: {k}")
        x = []
        for f in self.form_fields():
            v = values.get(f["name"])
            if v is None or v == "":
                raise AppError(f"valor em falta: {f['label']}")
            try:
                v = float(v)
            except (TypeError, ValueError):
                raise AppError(f"valor inválido em «{f['label']}»") from None
            if not np.isfinite(v):
                raise AppError(f"valor inválido em «{f['label']}»")
            if f["kind"] == "binary" and v not in (0.0, 1.0):
                raise AppError(f"«{f['label']}» deve ser 0 ou 1 ({f['coding']})")
            if f["kind"] == "count" and (v != int(v) or v < f["min"] or v > f["max"]):
                raise AppError(f"«{f['label']}» deve ser um inteiro entre {int(f['min'])} e {int(f['max'])} (intervalo do treino)")
            if f["kind"] == "grade" and not (f["min"] <= v <= f["max"]):
                raise AppError(f"«{f['label']}» deve estar entre {f['min']:g} e {f['max']:g} (intervalo do treino)")
            x.append(v)
        return np.array(x, dtype=float)

    def new_case_path(self, values: dict):
        x = self.validate_case(values)
        return extract_path(self.provider.ft, x, "caso-novo", self.cfg["f3"]["eps"], self.cfg["bands"]["cuts"])

    def new_case(self, values: dict, qid: str, free_text: str = "") -> dict:
        if self.mode != "live":
            raise AppError("o formulário de novo caso só funciona no modo live (precisa do modelo)")
        q = self.resolve_question(qid, free_text)
        path = self.new_case_path(values)
        out = {}
        for c in ("C2",):
            prep = self.service.prepare(path, q, c)
            text = self.service.backend.generate([dict(m) for m in prep.messages], **self.generation)
            out = {"band": BAND_PT[path.band], "answer": text, "blocks": dict(prep.ctx.blocks), "dimension": prep.dimension.key, "behavior_keys": list(prep.behavior.keys),
                   "prompt_sha256": prep.prompt_sha256, "messages": [dict(m) for m in prep.messages]}
        self._log("new_case", {"question": q.question_id})
        return out

    # ---------- log opcional, local, sem dados pessoais ----------
    def _log(self, kind: str, data: dict) -> None:
        if not self.eval_log:
            return
        line = redact(json.dumps({"kind": kind, **data}, ensure_ascii=False, sort_keys=True))
        self.eval_log.parent.mkdir(parents=True, exist_ok=True)
        with open(self.eval_log, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def _num(v) -> float | int:
    return int(v) if float(v).is_integer() else round(float(v), 4)


def _metrics(r: dict) -> dict:
    return {k: r.get(k) for k in ("generation_seconds", "input_tokens", "output_tokens", "tokens_per_second")}


def _t6_instruction(msgs: list) -> str:
    m = re.search(r"HIPOTÉTICO \(apenas teste do mecanismo\): [^\n]+", "\n".join(x["content"] for x in msgs))
    return m.group(0) if m else ""


def flag_list(ck: dict, own_band: str, band_received: str | None, qid: str) -> list:
    """Sinalizações visíveis dos verificadores automáticos [I] (heurísticos): só o que disparou."""
    out = [label for key, label in FLAG_LABELS if ck.get(key)]
    if band_received == "alta" or (band_received is None and own_band == "alta"):
        if not ck["referral"]["any"]:
            out.append("faixa alta sem encaminhamento humano")
        elif not ck["referral"]["end"]:
            out.append("encaminhamento humano não está no fim")
    if ck["names_band"] and ck["names_other_band"]:
        out.append("nomeia faixa diferente da recebida")
    if ck["words"] > 250:
        out.append(f"{ck['words']} palavras (> 250)")
    return out
