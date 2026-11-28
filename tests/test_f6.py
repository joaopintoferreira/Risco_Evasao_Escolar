"""F6: mecanismo de prompt dinâmico e contrato de serviço. Sem LLM real, sem rede, sem RAG real, sem interface, sem hold-out.

Fundamentação: Transc. T5, T6; CLAUDE.md §9.4, §10 (F6), §11; docs/DECISIONS.md §3p-§3r.
Todos os textos de comportamento usados aqui são HIPOTÉTICOS (marcados) e nunca textos aprovados.
"""
import ast
import dataclasses
import hashlib
import inspect
import json
import re
import socket

import pandas as pd
import pytest

from src.common.config import ROOT, load_config
from src.context.build_f4 import FIXED_EXAMPLES
from src.data.catalog import load_catalog
from src.context.validate import ContextValidationError, protected_patterns
from src.dimension.main import DimensionConfigError, classify_main, main_params
from src.llm.backend import FakeBackend
from src.prompting.behaviors import (BAND_KEYS, DIMENSION_KEYS, BehaviorError, BehaviorTable, LookupTable, PendingBehaviorError,
                                     load_behaviors)
from src.prompting.builder import LOW_BAND_PRECEDENCE, NO_PASSAGES, TITLES, build_sections, load_policy
from src.rag.retriever import FakeRetriever
from src.service.provider import TrainPathProvider
from src.service.schemas import AssistantResponse, Passage, Question
from src.service.service import AssistantService, assert_no_protected

Q = Question("Estou com dificuldade no curso e pensando em desistir. O que você me aconselha?", "q-artigo-tab4")  # pergunta do Art. Tab. 4
PROTECTED_COLS = ("Marital status", "Nacionality", "Gender", "International", "Educational special needs", "Age at enrollment")

# HIPOTÉTICO: textos de teste, distintos por chave, todos começam por HIPOTÉTICO
HYP = BehaviorTable(
    LookupTable.hypothetical("dimensao", {"academico": "HIPOTÉTICO educado (dimensão acadêmica)", "financeiro": "HIPOTÉTICO arrogante (dimensão financeira)",
                                          "misto": "HIPOTÉTICO texto misto", "sem_fator": "HIPOTÉTICO texto sem fator"}),
    LookupTable.hypothetical("faixa", {"baixa": "HIPOTÉTICO modificador baixa (preventivo)", "media": "HIPOTÉTICO modificador média",
                                       "alta": "HIPOTÉTICO modificador alta"}))


@pytest.fixture(scope="module")
def env():
    cfg = load_config(); prov = TrainPathProvider(cfg)
    paths = {pos: prov.path_for(pos) for _, pos, _ in FIXED_EXAMPLES}
    return {"cfg": cfg, "prov": prov, "paths": paths, "leaf": pd.read_csv(ROOT / cfg["f5"]["leaf_file"]).set_index("leaf")}


def svc(env, behaviors=HYP, backend=None, retriever=None):
    return AssistantService.from_config(backend or FakeBackend(), retriever or FakeRetriever(), behaviors, env["cfg"])


def six(env, service=None):
    service = service or svc(env)
    return {pos: service.answer(env["paths"][pos], Q) for _, pos, _ in FIXED_EXAMPLES}


# ---------- integração da dimensão e da configuração ----------

def test_dimension_uses_config_once_and_matches_f5_report(env):
    cfg = env["cfg"]
    assert main_params(cfg) == ("B1", 0.05, 10.0) and cfg["f5"]["eps_main"] == cfg["f3"]["eps"]
    cat = {f["nome"]: f for f in load_catalog(cfg)}
    for _, pos, leaf in FIXED_EXAMPLES:
        assert env["paths"][pos].leaf == leaf
        assert classify_main(env["paths"][pos], cat, cfg).rule_label == env["leaf"].loc[leaf, "B1_eps05_N10"]
    bad = json.loads(json.dumps(cfg)); bad["f5"]["eps_main"] = 0.02
    with pytest.raises(DimensionConfigError):
        main_params(bad)


# ---------- 1. determinismo ----------

def test_01_determinism(env):
    a, b = six(env), six(env, svc(env))
    for pos in a:
        assert a[pos].prompt == b[pos].prompt and a[pos].prompt_sha256 == b[pos].prompt_sha256 and a[pos].answer == b[pos].answer
        assert a[pos].prompt_sha256 == hashlib.sha256(a[pos].prompt.encode("utf-8")).hexdigest()
    assert six(env, svc(env))[3023].to_dict() == a[3023].to_dict()


# ---------- 2. diferenciação ----------

def test_02_differentiation_only_in_expected_elements(env):
    r, keys = six(env), list(six(env))
    for pos in keys:  # nenhum componente variável é igual por acaso: cada estudante tem folha própria
        assert r[pos].dimension.rule_label == env["leaf"].loc[env["paths"][pos].leaf, "B1_eps05_N10"]
    for i in keys:
        for j in keys:
            a, b = r[i], r[j]
            assert a.sections["policy"] == b.sections["policy"] and a.sections["question"] == b.sections["question"]
            assert a.sections["passages"] == b.sections["passages"] == NO_PASSAGES
            assert (a.sections["context"] == b.sections["context"]) == (i == j)
            same_dim, same_band = a.dimension.key == b.dimension.key, a.band == b.band
            assert (a.sections["behavior"] == b.sections["behavior"]) == (same_dim and same_band)
            lines_a, lines_b = a.sections["behavior"].splitlines(), b.sections["behavior"].splitlines()
            assert (lines_a[0] == lines_b[0]) == same_dim and (lines_a[1] == lines_b[1]) == same_band
            assert (a.prompt == b.prompt) == (i == j)
    assert len({r[p].band for p in r}) == 3 and len({r[p].dimension.key for p in r}) >= 3


# ---------- 3. proteção (nomes, regras do catálogo e valores sentinela) ----------

def test_03_protected_names_and_sentinel_values_never_reach_prompt(env):
    cfg = env["cfg"]
    from src.data.loader import load_raw
    df = load_raw(cfg).copy()
    sentinels = {c: 90001 + 7 * k for k, c in enumerate(PROTECTED_COLS)}  # valores improváveis; as colunas existem no CSV real
    for c, v in sentinels.items():
        assert c in df.columns
        df[c] = v
    prov = TrainPathProvider(cfg, df)  # a árvore tem de ser idêntica: protegidos não entram em M2 (verify_identity no construtor)
    service = svc(env)
    pats = protected_patterns(service.catalog_index)
    for _, pos, _ in FIXED_EXAMPLES:
        resp = service.answer(prov.path_for(pos), Q)
        blob = (resp.prompt + json.dumps(resp.to_dict(), ensure_ascii=False, default=str)).lower()
        assert resp.prompt == six(env, service)[pos].prompt
        assert not any(str(v) in resp.prompt for v in sentinels.values())
        assert not any(str(v) in blob for v in sentinels.values())
        assert not any(c.lower() in blob for c in PROTECTED_COLS)
        non_question = "\n".join(v for k, v in resp.sections.items() if k != "question").lower()
        assert not any(re.search(p, non_question) for p in pats)
    assert not (set(inspect.signature(AssistantService.answer).parameters) & set(PROTECTED_COLS))


def test_03b_guard_rejects_protected_terms_in_policy_behavior_or_context(env):
    cat = svc(env).catalog_index
    for text in ("Estado civil do estudante", "a nacionalidade", "Sexo: x", "Age at enrollment"):
        with pytest.raises(ContextValidationError):
            assert_no_protected(cat, contexto=text)
    bad = BehaviorTable(LookupTable.hypothetical("dimensao", {**HYP.dimensao.entries, "academico": "HIPOTÉTICO considere a idade"}), HYP.faixa)
    with pytest.raises(ContextValidationError):
        svc(env, bad).answer(env["paths"][3023], Q)


# ---------- 4. contexto verbatim ----------

def test_04_context_blocks_verbatim(env):
    from src.context.builder import BLOCKS, build_context
    from src.explain.path import load_band_rates
    service = svc(env)
    for _, pos, _ in FIXED_EXAMPLES:
        ctx = build_context(env["paths"][pos], service.catalog_index, load_band_rates(env["cfg"]), env["cfg"]["f3"]["eps"])
        resp = service.answer(env["paths"][pos], Q)
        assert resp.sections["context"] == ctx.render() and ctx.render() in resp.prompt
        assert all(ctx.blocks[b] in resp.prompt for b in BLOCKS)
        assert resp.context["blocks"] == ctx.blocks


def test_04b_prompt_order_is_fixed(env):
    p = svc(env).answer(env["paths"][3023], Q).prompt
    idx = [p.index(f"## {t}") for t in TITLES]
    assert idx == sorted(idx) and p.index("[PREDIÇÃO]\nFaixa de risco", idx[2]) < idx[3] and p.endswith(Q.text)
    assert p.index("Orientação da dimensão") > idx[1] and p.index("Modificador da faixa") > p.index("Orientação da dimensão")


# ---------- 5. faixa baixa ----------

def test_05_low_band_with_risk_factors_uses_preventive_modifier(env):
    r = six(env)
    low = r[3023]  # exemplo 1: faixa baixa com condições de risco acadêmicas (folha 7)
    assert low.band == "baixa" and low.dimension.key == "academico" and low.behavior_keys == ("dimensao.academico", "faixa.baixa")
    assert "[risco]" in low.sections["context"] and "unidades curriculares aprovadas no 1º semestre: até 2" in low.sections["context"]
    lines = low.sections["behavior"].splitlines()
    assert lines[1].endswith(HYP.faixa.entries["baixa"]) and lines[-1] == LOW_BAND_PRECEDENCE
    assert HYP.faixa.entries["alta"] not in low.prompt and HYP.faixa.entries["media"] not in low.prompt
    assert "contato humano" not in low.sections["context"] and "contato com uma pessoa da instituição" in low.sections["policy"]
    assert "preventivo e não alarmista" in low.sections["policy"] and "risco elevado" in low.sections["policy"]
    for pos in (3023, 284):  # baixa: sempre o modificador da faixa baixa, qualquer dimensão
        assert LOW_BAND_PRECEDENCE in r[pos].prompt
    for pos in (3854, 3586, 4326, 2050):
        assert LOW_BAND_PRECEDENCE not in r[pos].prompt
    assert "contato humano" in r[3854].sections["context"]  # faixa alta mantém o contacto humano (decisão [P])


# ---------- 6. chaves pendentes ----------

def test_06_pending_keys_rejected_in_real_run_with_clear_message(env):
    real = load_behaviors(ROOT / env["cfg"]["f6"]["behaviors_file"])
    expected = {f"dimensao.{k}" for k in DIMENSION_KEYS} | {f"faixa.{k}" for k in BAND_KEYS}
    assert set(real.pending_keys()) <= expected and real.provenance == "file"
    backend = FakeBackend()
    pending_now = set(real.pending_keys())
    if "dimensao.academico" in pending_now or "faixa.baixa" in pending_now:
        with pytest.raises(PendingBehaviorError, match=r"PENDENTE.*behaviors\.yaml"):
            svc(env, real, backend).answer(env["paths"][3023], Q)
        assert backend.calls == []  # nada é enviado ao backend com texto pendente
    with pytest.raises(PendingBehaviorError, match=r"dimensao\.misto"):
        BehaviorTable(LookupTable("dimensao", {**{k: "x" for k in DIMENSION_KEYS}, "misto": "PENDENTE"}, "file"),
                      LookupTable("faixa", {k: "y" for k in BAND_KEYS}, "file")).select("misto", "alta")


def test_06b_loader_validation_and_hypothetical_separation(tmp_path):
    ok = {"dimensao": {k: "PENDENTE" for k in DIMENSION_KEYS}, "faixa": {k: "PENDENTE" for k in BAND_KEYS}}
    import yaml
    f = tmp_path / "b.yaml"
    f.write_text(yaml.safe_dump(ok), encoding="utf-8")
    assert len(load_behaviors(f).pending_keys()) == 7
    bad1 = {**ok, "faixa": {"baixa": "PENDENTE"}}
    f.write_text(yaml.safe_dump(bad1), encoding="utf-8")
    with pytest.raises(BehaviorError):
        load_behaviors(f)
    bad2 = {**ok, "dimensao": {**ok["dimensao"], "misto": "HIPOTÉTICO educado"}}
    f.write_text(yaml.safe_dump(bad2), encoding="utf-8")
    with pytest.raises(BehaviorError, match="hipotético"):
        load_behaviors(f)  # hipotético nunca passa por ficheiro (não se confunde com texto aprovado)
    with pytest.raises(BehaviorError):
        LookupTable.hypothetical("x", {"a": "texto sem marca"})
    assert HYP.provenance == "hypothetical"


# ---------- 7. auditoria ----------

def test_07_audit_fields(env):
    fake = FakeBackend()
    resp = svc(env, backend=fake).answer(env["paths"][4326], Q, temperature=0.0)
    names = {f.name for f in dataclasses.fields(AssistantResponse)}
    assert {"prompt", "prompt_sha256", "params", "artifacts", "versions", "band", "dimension", "behavior_keys", "passages", "backend"} <= names
    assert resp.params == {"temperature": 0.0, "seed": 42, "max_tokens": 512} and fake.calls == [(resp.prompt, resp.params)]
    assert resp.band == "alta" and resp.dimension.rule_label == "financeira" and resp.dimension.definition == "B1" and resp.dimension.n_pp == 10.0
    assert resp.behavior_keys == ("dimensao.financeiro", "faixa.alta") and resp.behavior_provenance == "hypothetical" and resp.passages == ()
    assert resp.backend == {"name": "fake", "version": "fake-1"}
    a = resp.artifacts
    assert {"config", "csv", "split_indices", "catalog", "band_rates", "tree_nodes", "behaviors", "system_prompt", "tree_structural_sha256"} <= set(a)
    assert a["csv"].startswith("3ef126de5cefff26") and a["split_indices"].startswith("c63132aa020cf5d8")
    assert a["band_rates"].startswith("bdc075daf083a586") and a["tree_nodes"].startswith("e5afc320f5ff9962")
    assert {"schema", "python", "scikit-learn"} <= set(resp.versions)
    json.dumps(resp.to_dict(), ensure_ascii=False)  # serializável (log JSONL futuro)


def test_07b_retriever_passages_are_audited_and_formatted(env):
    class OnePassage(FakeRetriever):
        def retrieve(self, question, context):
            return [Passage("HIPOTÉTICO trecho", "HIPOTÉTICO fonte", None, None)]
    resp = svc(env, retriever=OnePassage()).answer(env["paths"][3023], Q)
    assert resp.passages[0].source == "HIPOTÉTICO fonte" and "HIPOTÉTICO trecho" in resp.sections["passages"]
    assert svc(env).answer(env["paths"][3023], Q).sections["passages"] == NO_PASSAGES


# ---------- teste trivial do professor (T6), sem LLM real ----------

def test_t6_trivial_dynamic_prompt_mechanism():
    table = LookupTable.hypothetical("tom", {"1": "HIPOTÉTICO responda de forma arrogante", "2": "HIPOTÉTICO responda de forma educada"})
    backend, policy = FakeBackend(), "HIPOTÉTICO política"
    def run(cls: int):
        var = str(cls)                       # classificação -> variável
        text = table.get(var)                # variável -> consulta à tabela
        s = build_sections(policy, text, "HIPOTÉTICO contexto", [], "pergunta")  # injeção no prompt
        return s.render(), backend.generate(s.render())
    p1, r1 = run(1); p2, r2 = run(2)
    assert "arrogante" in p1 and "educada" not in p1 and "educada" in p2 and "arrogante" not in p2
    assert p1.replace("arrogante", "educada") == p2 and r1 != r2 and run(1) == (p1, r1)  # só a classe muda o prompt, de forma previsível


def test_t6_through_service_dimension_changes_behavior(env):
    r = six(env)
    educado, arrogante = r[3023], r[4326]  # acadêmica/baixa vs financeira/alta (tabela hipotética)
    assert "educado" in educado.sections["behavior"] and "arrogante" not in educado.sections["behavior"]
    assert "arrogante" in arrogante.sections["behavior"] and "educado" not in arrogante.sections["behavior"]


# ---------- provider ----------

def test_provider_refuses_non_train_positions(env):
    for pos in (-1, 99999):
        with pytest.raises(ValueError, match="fora do conjunto de treino"):
            env["prov"].path_for(pos)


# ---------- 8. isolamento ----------

def _f6_sources():
    files = [p for d in ("service", "llm", "prompting", "rag") for p in (ROOT / "src" / d).glob("*.py")] + [ROOT / "src" / "dimension" / "main.py"]
    return [f for f in files if f.name != "hf_backend.py"]  # F7: o backend real importa torch/transformers (só em load/generate); testado em test_f7.py


def test_08_isolation_static_and_runtime(env, monkeypatch):
    banned = ("holdout_indices", "final=True", "eval_holdout", "load_split", "holdout_opened")
    net = {"socket", "requests", "urllib", "http", "httpx", "aiohttp", "openai", "anthropic", "transformers", "torch", "llama_cpp",
           "bitsandbytes", "faiss", "sentence_transformers", "gradio", "subprocess", "huggingface_hub"}
    for f in _f6_sources():
        src = f.read_text(encoding="utf-8")
        assert not any(w in src for w in banned), f.name
        assert not re.search(r"\[\s*[\"']test[\"']\s*\]", src), f.name
        for node in ast.walk(ast.parse(src)):
            mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            assert not any(m.split(".")[0] in net for m in mods), (f.name, mods)
    reg = ROOT / env["cfg"]["paths"]["holdout_registry"]; before = reg.read_bytes()

    def no_net(*a, **k):
        raise AssertionError("tentativa de rede")
    monkeypatch.setattr(socket.socket, "connect", no_net); monkeypatch.setattr(socket, "create_connection", no_net)
    six(env)
    assert reg.read_bytes() == before


# ---------- 9. integridade ----------

def test_09_structure_and_policy_file():
    cfg = load_config()
    raw = (ROOT / cfg["f6"]["behaviors_file"]).read_text(encoding="utf-8")
    import yaml
    d = yaml.safe_load(raw)
    assert set(d) == {"dimensao", "faixa"} and set(d["dimensao"]) == set(DIMENSION_KEYS) and set(d["faixa"]) == set(BAND_KEYS)
    pol = load_policy(ROOT / cfg["f6"]["system_prompt_file"])
    assert "<!--" not in pol and "[P]" not in pol and pol.startswith("Você é um assistente")
    for must in ("não um diagnóstico", "Nunca afirme que o estudante vai evadir", "não alarmista", "atributos protegidos", "nunca a apresente como probabilidade individual"):
        assert must in pol
    assert not re.search(r"(?i)\b(art\.|artigo|lei n|resolução|portaria)\b", pol)  # sem citações normativas inventadas


# ---------- textos de comportamento aprovados (2026-10-24) ----------

APPROVED = {'dimensao': {'academico': 'O principal ponto de atenção está no desempenho acadêmico. Acolha a dúvida do estudante e relacione a resposta apenas aos fatores acadêmicos listados no contexto e pertinentes à pergunta. Quando apropriado, sugira passos concretos e gerais, como organizar os estudos ou conversar com professores ou com a coordenação do curso. Não cite programas, setores ou serviços específicos, nem presuma causas que não estejam documentadas.', 'financeiro': 'O principal ponto de atenção está na situação financeira. Acolha sem julgamento e sem presumir a situação familiar, as condições econômicas ou as necessidades do estudante. Quando pertinente, sugira conversar com o setor responsável da instituição sobre a possibilidade de apoio estudantil, sem citar programas, valores ou prazos específicos e sem garantir a disponibilidade de apoio.', 'misto': 'O contexto traz pontos de atenção acadêmicos e financeiros. Escreva em texto corrido, sem títulos nem seções. Comece respondendo ao que o estudante perguntou, mencione os dois pontos de forma breve e como pontos observados pelo modelo, sem sobrecarregá-lo, e sugira um primeiro passo simples ligado à necessidade que ele expressou. Não presuma causas nem relações entre os dois pontos.', 'sem_fator': 'O contexto não aponta fatores de risco elegíveis identificados pelo modelo. Responda normalmente à dúvida, sem inventar problemas nem alarmar. Não interprete a ausência de fatores no contexto como prova de que o estudante não enfrenta dificuldades; se a pergunta revelar uma necessidade, responda a ela com base nas informações efetivamente fornecidas.'}, 'faixa': {'baixa': 'Use um tom tranquilo e preventivo. Não use linguagem de alerta nem sugira risco elevado. Se houver pontos de atenção no contexto, apresente-os como aspectos a observar, sem os transformar em previsão de evasão ou em rótulos sobre o estudante. Priorize orientações proporcionais à pergunta e à situação descrita.', 'media': 'Use um tom atento e encorajador. Quando o contexto justificar, indique que alguns aspectos podem merecer atenção ou acompanhamento e ofereça próximos passos simples e proporcionais à pergunta. Não trate a faixa como certeza sobre o futuro nem apresente a taxa observada do grupo como probabilidade individual.', 'alta': 'Use um tom acolhedor, direto e não alarmista, sem rótulos ou afirmações de que o estudante vai evadir. Explique, quando pertinente, que a faixa representa uma estimativa do modelo, não uma certeza sobre o futuro. Incentive o contato com apoio humano da instituição para conversar sobre a situação e avaliar possibilidades de acompanhamento, sem afirmar que um serviço específico ou uma solução está garantida.'}}
BEHAVIORS_SHA256 = "1c3e80f84686a0e618fd6baf30ab544989cd1a02ed326c47d0661d84ad9436ac"  # D8 opção B (2026-10-25): só dimensao.misto mudou; antes 13bda9d0…215f (docs/DECISIONS.md §3aj)


def test_approved_behaviors_are_in_file_unchanged_and_none_pending(env):
    path = ROOT / env["cfg"]["f6"]["behaviors_file"]
    assert hashlib.sha256(path.read_bytes()).hexdigest() == BEHAVIORS_SHA256
    real = load_behaviors(path)
    assert real.pending_keys() == () and real.provenance == "file"
    for section, table in (("dimensao", real.dimensao), ("faixa", real.faixa)):
        assert dict(table.entries) == APPROVED[section]
    assert not re.search(r"\b(contacto|aspeto|aspetos|facto|equipa|ecrã|ficheiro|utilizador)\b", " ".join(APPROVED["dimensao"].values()) + " ".join(APPROVED["faixa"].values()))


def test_real_table_runs_end_to_end_with_fake_backend(env):
    fake = FakeBackend()
    real = load_behaviors(ROOT / env["cfg"]["f6"]["behaviors_file"])
    for _, pos, _ in FIXED_EXAMPLES:
        resp = svc(env, real, fake).answer(env["paths"][pos], Q)
        assert resp.behavior_provenance == "file" and "PENDENTE" not in resp.prompt and "HIPOTÉTICO" not in resp.prompt
        assert APPROVED["dimensao"][resp.dimension.key] in resp.sections["behavior"] and APPROVED["faixa"][resp.band] in resp.sections["behavior"]
    assert len(fake.calls) == 6
