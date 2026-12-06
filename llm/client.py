"""LLM 客户端：OpenAI 兼容协议，三档后端自动降级。

为什么不是「只装 openai SDK」：这个仓库要能在一台**没网也没装 SDK** 的答辩电脑上
跑起来（演示价值 > 依赖整洁）。所以：

============  ==========================================  ==================
优先级        实现                                        触发条件
============  ==========================================  ==================
1             ``openai`` SDK（官方推荐）                  `import openai` 成功
2             ``litellm``（多供应商统一入口）               `import litellm` 成功
3             标准库 ``urllib``（自己拼 JSON）             上面两个都没有
============  ==========================================  ==================

三者行为一致：都打 ``POST {api_base}/chat/completions``，都读
``choices[0].message.content`` 与 ``usage.prompt_tokens/completion_tokens``。

安全约束（写进代码而不是文档）：
- :meth:`LLMConfig.public` 永远不含 key；
- 异常信息里若出现 key 片段，统一替换成 ``***``；
- 账本只记 ``key_fingerprint``（sha256 前 8 位），可用于「换没换 key」的审计。
"""

from __future__ import annotations

import asyncio
import hashlib
import importlib.util
import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping, Sequence

DEFAULT_API_BASE = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-chat"
DEFAULT_TIMEOUT = 90.0
DEFAULT_MAX_TOKENS = 2048


class LLMError(RuntimeError):
    """调用失败（网络 / 鉴权 / 限流 / 返回格式）。上层一律降级，不向上抛。"""

    def __init__(self, message: str, *, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


def _redact(text: str, secret: str) -> str:
    """把 secret 从错误信息里抹掉（HTTP 报错常把请求体/头回显出来）。"""
    if not secret:
        return text
    cleaned = text.replace(secret, "***")
    if len(secret) > 8:
        cleaned = cleaned.replace(secret[:8], "***").replace(secret[-8:], "***")
    return cleaned


@dataclass(slots=True)
class LLMConfig:
    """一次请求携带的模型配置（来自前端 localStorage，随 body 传来）。"""

    api_base: str = DEFAULT_API_BASE
    api_key: str = ""
    model: str = DEFAULT_MODEL
    temperature: float = 0.3
    max_tokens: int = DEFAULT_MAX_TOKENS
    timeout: float = DEFAULT_TIMEOUT

    # ------------------------------------------------------------------ 构造
    @classmethod
    def from_payload(cls, data: Mapping[str, Any] | "LLMConfig" | None) -> "LLMConfig":
        """接受 ``None`` / 前端 dict / 已构造实例，统一成配置对象。"""
        if isinstance(data, LLMConfig):
            return data
        if not data:
            return cls()
        raw = dict(data)
        base = str(raw.get("api_base") or raw.get("base_url") or DEFAULT_API_BASE).strip()
        key = str(raw.get("api_key") or raw.get("key") or "").strip()
        model = str(raw.get("model") or DEFAULT_MODEL).strip()
        return cls(
            api_base=base or DEFAULT_API_BASE,
            api_key=key,
            model=model or DEFAULT_MODEL,
            temperature=float(raw.get("temperature") or 0.3),
            max_tokens=int(raw.get("max_tokens") or DEFAULT_MAX_TOKENS),
            timeout=float(raw.get("timeout") or DEFAULT_TIMEOUT),
        )

    # ------------------------------------------------------------------ 属性
    @property
    def enabled(self) -> bool:
        """有 key 才算启用；没有 key 时调用方必须走规则模板。"""
        return bool(self.api_key)

    @property
    def key_fingerprint(self) -> str:
        """key 的短指纹（只用于审计「换没换 key」，不可逆）。"""
        if not self.api_key:
            return ""
        return hashlib.sha256(self.api_key.encode("utf-8")).hexdigest()[:8]

    def public(self) -> dict[str, Any]:
        """可安全落账本/打日志的视图（**不含 key**）。"""
        return {
            "api_base": self.api_base,
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "key_fingerprint": self.key_fingerprint,
            "enabled": self.enabled,
        }


@dataclass(slots=True)
class LLMReply:
    """一次成功调用的结果。"""

    text: str
    model: str
    backend: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    elapsed_ms: int = 0
    #: 便于调用方把「这一枪打给谁」写进账本
    purpose: str = "generic"

    @property
    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens

    def as_payload(self, *, extra: Mapping[str, Any] | None = None) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "purpose": self.purpose,
            "model": self.model,
            "backend": self.backend,
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
            "elapsed_ms": self.elapsed_ms,
            "chars": len(self.text),
        }
        if extra:
            payload.update(extra)
        return payload


def _completion_url(api_base: str) -> str:
    """拼出 ``chat/completions`` 端点，兼容 ``…/v1`` 与裸域名两种写法。"""
    base = (api_base or DEFAULT_API_BASE).strip().rstrip("/")
    if base.endswith("/chat/completions"):
        return base
    if base.endswith("/v1"):
        return f"{base}/chat/completions"
    # DeepSeek 的根域名直接吃 /chat/completions；OpenAI/Ollama 需要 /v1
    return f"{base}/chat/completions"


def _v1_variant(url: str) -> str:
    if "/v1/" in url:
        return url
    return url.replace("/chat/completions", "/v1/chat/completions")


def _backend_available(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):  # 某些打包环境下 find_spec 会抛
        return False


def _pick_backend() -> str:
    forced = (os.environ.get("AI4S_LLM_BACKEND") or "").strip().lower()
    if forced in {"openai", "litellm", "http"}:
        return forced
    if _backend_available("openai"):
        return "openai"
    if _backend_available("litellm"):
        return "litellm"
    return "http"


class LLMClient:
    """一个 run 共用一个客户端（连接与统计可复用）。"""

    def __init__(self, config: LLMConfig) -> None:
        self.config = config
        self.backend = _pick_backend()

    # ------------------------------------------------------------------ 入口
    async def chat(
        self,
        messages: Sequence[Mapping[str, str]],
        *,
        json_mode: bool = False,
        max_tokens: int | None = None,
        temperature: float | None = None,
        purpose: str = "generic",
    ) -> LLMReply:
        """调一次模型。失败抛 :class:`LLMError`，由调用方降级。"""
        if not self.config.enabled:
            raise LLMError("未配置 API Key（后端据此回退规则模板）")

        started = time.perf_counter()
        tokens = max_tokens or self.config.max_tokens
        temperature = self.config.temperature if temperature is None else temperature

        try:
            text, prompt_tokens, completion_tokens, model = await asyncio.to_thread(
                self._call_sync,
                [dict(item) for item in messages],
                json_mode,
                tokens,
                temperature,
            )
        except LLMError as exc:
            raise LLMError(_redact(str(exc), self.config.api_key), status=exc.status) from None
        except Exception as exc:  # noqa: BLE001 - 第三方 SDK 的异常类型不可控
            raise LLMError(_redact(f"{type(exc).__name__}: {exc}", self.config.api_key)) from None

        elapsed_ms = int((time.perf_counter() - started) * 1000)
        return LLMReply(
            text=text,
            model=model or self.config.model,
            backend=self.backend,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            elapsed_ms=elapsed_ms,
            purpose=purpose,
        )

    # ------------------------------------------------------------------ 实现
    def _call_sync(
        self,
        messages: list[dict[str, str]],
        json_mode: bool,
        max_tokens: int,
        temperature: float,
    ) -> tuple[str, int, int, str]:
        if self.backend == "openai":
            return self._via_openai(messages, json_mode, max_tokens, temperature)
        if self.backend == "litellm":
            return self._via_litellm(messages, json_mode, max_tokens, temperature)
        return self._via_http(messages, json_mode, max_tokens, temperature)

    def _via_openai(
        self,
        messages: list[dict[str, str]],
        json_mode: bool,
        max_tokens: int,
        temperature: float,
    ) -> tuple[str, int, int, str]:
        import openai  # type: ignore[import-not-found]

        client = openai.OpenAI(
            base_url=self.config.api_base,
            api_key=self.config.api_key,
            timeout=self.config.timeout,
        )
        kwargs: dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        completion = client.chat.completions.create(**kwargs)
        text = (completion.choices[0].message.content or "").strip()
        usage = getattr(completion, "usage", None)
        return (
            text,
            int(getattr(usage, "prompt_tokens", 0) or 0),
            int(getattr(usage, "completion_tokens", 0) or 0),
            str(getattr(completion, "model", "") or self.config.model),
        )

    def _via_litellm(
        self,
        messages: list[dict[str, str]],
        json_mode: bool,
        max_tokens: int,
        temperature: float,
    ) -> tuple[str, int, int, str]:
        import litellm  # type: ignore[import-not-found]

        kwargs: dict[str, Any] = {
            "model": f"openai/{self.config.model}",
            "messages": messages,
            "api_base": self.config.api_base,
            "api_key": self.config.api_key,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "timeout": self.config.timeout,
        }
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        completion = litellm.completion(**kwargs)
        text = (completion["choices"][0]["message"]["content"] or "").strip()
        usage = completion.get("usage") or {}
        return (
            text,
            int(usage.get("prompt_tokens") or 0),
            int(usage.get("completion_tokens") or 0),
            str(completion.get("model") or self.config.model),
        )

    def _via_http(
        self,
        messages: list[dict[str, str]],
        json_mode: bool,
        max_tokens: int,
        temperature: float,
    ) -> tuple[str, int, int, str]:
        """零依赖兜底：直接 POST OpenAI 兼容接口。"""
        body: dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        if json_mode:
            body["response_format"] = {"type": "json_object"}

        url = _completion_url(self.config.api_base)
        status, raw = self._post(url, body)
        if status == 404 and "/v1/" not in url:
            status, raw = self._post(_v1_variant(url), body)
        if status >= 400:
            raise LLMError(f"HTTP {status}: {self._brief(raw)}", status=status)

        try:
            data = json.loads(raw)
            choice = data["choices"][0]
            text = (choice.get("message") or {}).get("content") or ""
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            raise LLMError(f"响应不是 OpenAI 兼容格式：{self._brief(raw)}（{exc}）") from None

        usage = data.get("usage") or {}
        return (
            str(text).strip(),
            int(usage.get("prompt_tokens") or 0),
            int(usage.get("completion_tokens") or 0),
            str(data.get("model") or self.config.model),
        )

    # ------------------------------------------------------------------ HTTP 细节
    def _post(self, url: str, body: Mapping[str, Any]) -> tuple[int, str]:
        request = urllib.request.Request(
            url,
            data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.config.api_key}",
                "User-Agent": "ai4s-survey-workbench/0.7",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.config.timeout) as response:
                return int(response.status), response.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:  # 4xx/5xx 带 body，读出来便于排错
            return int(exc.code), exc.read().decode("utf-8", "replace")
        except urllib.error.URLError as exc:
            raise LLMError(f"连接 {url} 失败：{exc.reason}") from None
        except TimeoutError:
            raise LLMError(f"连接 {url} 超时（{self.config.timeout:.0f}s）") from None

    @staticmethod
    def _brief(raw: str, limit: int = 240) -> str:
        text = " ".join((raw or "").split())
        return text[:limit]
