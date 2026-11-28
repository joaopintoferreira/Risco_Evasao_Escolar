"""F7: backend real (Hugging Face transformers + bitsandbytes 4 bits NF4). `torch` e `transformers` só são importados em `load()`.

Fundamentação: CLAUDE.md §9.6, §14 (Colab), §10 (F7); docs/DECISIONS.md §3y (D6). Greedy: `do_sample=False`, sem `temperature`.
O token de acesso (se existir) só é usado na chamada de carregamento; não é guardado, impresso nem registado.
Execução real: Colab com GPU, pelo autor. Em CPU/teste usa-se FakeBackend; este módulo é testado só até ao limite do import tardio.
"""
import re
import time

from src.llm.backend import LLMBackend

SECRET_RE = re.compile(r"(hf_[A-Za-z0-9]{10,}|ghp_[A-Za-z0-9]{10,}|github_pat_[A-Za-z0-9_]{10,}|gho_[A-Za-z0-9]{10,}|Bearer\s+[A-Za-z0-9._\-]{10,})")


def redact(text: str) -> str:
    return SECRET_RE.sub("[REDIGIDO]", str(text))


class BackendError(RuntimeError):
    """Erro do backend com mensagem já sem segredos."""


SHA_RE = re.compile(r"^[0-9a-f]{40}$")


def sha_from_cache(model_id: str, revision: str | None, hub_cache) -> str | None:
    """SHA do snapshot lido da cache local do Hugging Face (`models--org--nome/refs/<revisão>`; leitura de ficheiro, sem rede)."""
    from pathlib import Path
    if revision and SHA_RE.match(revision):
        return revision
    ref = Path(hub_cache) / ("models--" + model_id.replace("/", "--")) / "refs" / (revision or "main")
    try:
        sha = ref.read_text().strip()
    except OSError:
        return None
    return sha if SHA_RE.match(sha) else None


class HFBackend(LLMBackend):
    name = "hf-transformers"

    def __init__(self, model_id: str, *, revision: str | None = None, quantization: str = "nf4", compute_dtype: str = "float16"):
        if quantization != "nf4" or compute_dtype != "float16":
            raise BackendError("configuração não suportada: só NF4 com float16 (D6)")
        self.model_id, self.revision, self.quantization, self.compute_dtype = model_id, revision, quantization, compute_dtype
        self.version = f"{model_id}@{revision or 'sem-revisão-fixada'}|{quantization}|{compute_dtype}"
        self.model = self.tokenizer = None
        self.model_commit: str | None = None
        self.model_commit_source: str | None = None
        self.last_metrics = {}

    def load(self, token: str | None = None) -> dict:
        """Carrega tokenizer e modelo na GPU. Devolve metadados do carregamento (tempo e memória), registados à parte da geração."""
        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        except ImportError as e:
            raise BackendError(f"dependências de LLM ausentes ({type(e).__name__}): instale requirements-colab.txt") from None
        if not torch.cuda.is_available():
            raise BackendError("GPU CUDA indisponível: o backend real exige GPU (Colab T4)")
        t0 = time.perf_counter()
        token_for_api = token  # variável local: o token não é guardado no objeto nem registado
        try:
            bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4", bnb_4bit_compute_dtype=torch.float16)
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_id, revision=self.revision, token=token)
            self.model = AutoModelForCausalLM.from_pretrained(self.model_id, revision=self.revision, token=token, quantization_config=bnb,
                                                              device_map={"": 0}, torch_dtype=torch.float16)
        except torch.cuda.OutOfMemoryError:
            raise BackendError("memória de GPU insuficiente ao carregar o modelo") from None
        except Exception as e:  # mensagem filtrada: nunca propagar o texto original (pode conter URL/credenciais)
            raise BackendError(f"falha ao carregar o modelo ({type(e).__name__}): {redact(e)[:300]}") from None
        self.model.eval()
        self.model_commit, self.model_commit_source = self._resolve_commit(token_for_api)
        return {"load_seconds": round(time.perf_counter() - t0, 3), "model_commit": self.model_commit, "model_commit_source": self.model_commit_source,
                "model_id": self.model_id, "model_revision_requested": self.revision,
                "gpu_mem_after_load_mb": round(torch.cuda.memory_allocated() / 2**20, 1), "gpu_name": torch.cuda.get_device_name(0)}

    def _resolve_commit(self, token) -> tuple:
        """SHA do snapshot do modelo: (1) config do modelo; (2) cache local `refs`; (3) API do Hub (só metadados). (sha, origem) ou (None, None)."""
        sha = getattr(self.model.config, "_commit_hash", None)
        if sha and SHA_RE.match(str(sha)):
            return sha, "config"
        try:
            from huggingface_hub import constants
            sha = sha_from_cache(self.model_id, self.revision, constants.HF_HUB_CACHE)
            if sha:
                return sha, "cache_refs"
        except Exception:
            pass
        try:
            from huggingface_hub import HfApi
            sha = HfApi().model_info(self.model_id, revision=self.revision, token=token).sha
            if sha and SHA_RE.match(str(sha)):
                return sha, "hub_api"
        except Exception:
            pass
        return None, None

    @staticmethod
    def effective_params(params: dict) -> dict:
        """Parâmetros efetivamente enviados a `generate`. Greedy por omissão; `temperature` só existe com do_sample=True."""
        n = params.get("max_new_tokens", params.get("max_tokens"))
        if n is None:
            raise BackendError("max_new_tokens em falta")
        eff = {"do_sample": bool(params.get("do_sample", False)), "max_new_tokens": int(n)}
        if eff["do_sample"]:
            eff["temperature"] = float(params["temperature"])
        return eff

    def generate(self, prompt, **params) -> str:
        if self.model is None:
            raise BackendError("modelo não carregado: chame load() primeiro")
        import torch
        eff = self.effective_params(params)
        if params.get("seed") is not None:
            torch.manual_seed(int(params["seed"]))
        try:
            enc = self.tokenizer.apply_chat_template(prompt if isinstance(prompt, list) else [{"role": "user", "content": prompt}], add_generation_prompt=True, tokenize=True,
                                                     return_tensors="pt", return_dict=True).to(self.model.device)
            n_in = int(enc["input_ids"].shape[1])
            torch.cuda.synchronize(); torch.cuda.reset_peak_memory_stats()
            t0 = time.perf_counter()
            with torch.no_grad():
                out = self.model.generate(**enc, pad_token_id=self.tokenizer.eos_token_id, **eff)
            torch.cuda.synchronize(); secs = time.perf_counter() - t0
        except torch.cuda.OutOfMemoryError:
            torch.cuda.empty_cache()
            raise BackendError("memória de GPU insuficiente durante a geração") from None
        except Exception as e:
            raise BackendError(f"falha na geração ({type(e).__name__}): {redact(e)[:300]}") from None
        new = out[0, n_in:]
        n_out = int(new.shape[0])
        self.last_metrics = {"input_tokens": n_in, "output_tokens": n_out, "generation_seconds": round(secs, 4),
                             "tokens_per_second": round(n_out / secs, 3) if secs > 0 else None,
                             "gpu_peak_mem_mb": round(torch.cuda.max_memory_allocated() / 2**20, 1),
                             "hit_max_new_tokens": n_out >= eff["max_new_tokens"], "effective_params": eff}
        return self.tokenizer.decode(new, skip_special_tokens=True).strip()
