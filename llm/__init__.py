"""LLM 接入层（step 7）。

设计目标：**有 Key 就走真模型，没 Key 就退回规则模板，任何情况下都不报错、不编数据**。

::

    backend/  ──LLMConfig──▶  agents/*.ask_llm()  ──▶  LLMClient.chat()
                                                        ├── 1) openai SDK（若已安装）
                                                        ├── 2) litellm（若已安装）
                                                        └── 3) 标准库 HTTP（OpenAI 兼容协议，零依赖兜底）

DeepSeek 走的就是 OpenAI 兼容协议，所以三档实现共用同一份 ``messages`` 与同一份
``(api_base, model, api_key)``；调用结果（token 数、耗时、模型名）会写进账本的
``model.called`` 事件——**但永远不会写入 api_key**（只写 8 位指纹）。
"""

from .client import (
    DEFAULT_API_BASE,
    DEFAULT_MODEL,
    LLMClient,
    LLMConfig,
    LLMError,
    LLMReply,
)
from .planner import llm_plan, merge_plan

__all__ = [
    "DEFAULT_API_BASE",
    "DEFAULT_MODEL",
    "LLMClient",
    "LLMConfig",
    "LLMError",
    "LLMReply",
    "llm_plan",
    "merge_plan",
]
