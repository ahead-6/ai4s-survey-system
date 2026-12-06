"""离线联调用的「假模型」：一个 OpenAI 兼容的最小 HTTP 服务。

用途：**没有 API Key / 答辩机器不能联网** 时，也能完整验证 LLM 链路（计划措辞 + 分节成文）。

    python scripts/mock_llm_server.py --port 9911
    # 另开一个终端，前端「⚙️ 模型设置」里填：
    #   API Base URL = http://127.0.0.1:9911/v1
    #   API Key      = mock（随便非空）
    #   模型          = mock-gpt

它只做两件事：
1. 收到「计划」类 prompt（user JSON 里有 ``steps``）→ 回一份 5 步计划的 JSON；
2. 收到「写作」类 prompt（user JSON 里有 ``papers``）→ 回 2–3 段中文，引用编号**只取自**给定 papers。

支持的端点：``POST /v1/chat/completions``、``POST /chat/completions``、``GET /healthz``。
**它不是产品代码**，不进 Docker 镜像；仅用于本地/答辩演示的确定性回归。
"""

from __future__ import annotations

import argparse
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

STEP_TITLES = {
    "literature_search": "主题检索",
    "data_analysis": "分类归档",
    "method_design": "提纲设计",
    "survey_writing": "分节写作",
    "citation_validation": "引用校验",
}


def _plan_reply(data: dict[str, Any]) -> str:
    topic = str(data.get("topic") or "研究主题")
    library = data.get("library") or {}
    papers = library.get("papers") or 0
    steps = []
    for item in data.get("steps") or []:
        agent = str(item.get("agent") or "")
        steps.append(
            {
                "agent": agent,
                "title": STEP_TITLES.get(agent, str(item.get("title") or agent)),
                "objective": f"围绕「{topic}」执行{STEP_TITLES.get(agent, agent)}：以库内 {papers} 篇真实元数据为输入，产出可核对的中间产物",
                "acceptance": [f"产出 {agent} 的版本化产物", "关键计数可被下一步复算"],
            }
        )
    return json.dumps(
        {"steps": steps, "rationale": f"先铺数据再做设计最后成文校验，适配「{topic}」这类需要 200 篇证据的综述"},
        ensure_ascii=False,
    )


def _write_reply(data: dict[str, Any]) -> str:
    papers = [item for item in (data.get("papers") or []) if isinstance(item, dict)]
    refs = [int(item["ref_no"]) for item in papers if isinstance(item.get("ref_no"), int)][:6]
    if not refs:
        return "本节暂无可用文献，暂不展开论述。"
    section = str(data.get("小节标题") or "本节")
    topic = str(data.get("综述主题") or "该方向")
    cited = "".join(f"[{n}]" for n in refs[:3])
    second = "".join(f"[{n}]" for n in refs[3:5]) or cited
    return (
        f"围绕「{topic}」，{section}的已有工作大致可以分成两类。"
        f"一类从表示层面入手，试图让中间推理更短、更可复用{cited}；"
        f"另一类从调度层面入手，按任务难度动态决定推理预算{second}。"
        "\n\n"
        f"两类工作在评测口径上并不统一：有的报告压缩率，有的报告精度损失，还有的只给出端到端时延。"
        f"因此跨论文比较时必须先对齐「压缩到多少 token、损失多少点」，否则数字没有可比性{cited}。"
        "\n\n"
        f"综合来看，{section}尚缺少一个统一的口径与公开基准，这也是后续工作可以切入的位置。"
    )


class Handler(BaseHTTPRequestHandler):
    server_version = "MockLLM/1.0"

    # ------------------------------------------------------------------ 路由
    def do_GET(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler 约定
        if self.path.rstrip("/") in {"", "/healthz"}:
            self._json({"status": "ok", "service": "mock-llm", "note": "离线演示用假模型"})
            return
        self.send_error(404, "not found")

    def do_POST(self) -> None:  # noqa: N802
        if not self.path.rstrip("/").endswith("/chat/completions"):
            self.send_error(404, "only /v1/chat/completions is supported")
            return
        length = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            self.send_error(400, "bad json")
            return

        messages = body.get("messages") or []
        user = next((str(item.get("content") or "") for item in messages if item.get("role") == "user"), "")
        data: dict[str, Any] = {}
        if user.strip().startswith("{"):
            try:
                data = json.loads(user)
            except json.JSONDecodeError:
                data = {}

        if "steps" in data:
            content = _plan_reply(data)
        elif "papers" in data:
            content = _write_reply(data)
        else:
            content = "（mock）已收到请求，但 prompt 里既没有 steps 也没有 papers。"

        prompt_tokens = max(1, len(user) // 4)
        completion_tokens = max(1, len(content) // 4)
        self._json(
            {
                "id": "mock-" + str(abs(hash(content)) % 10**8),
                "object": "chat.completion",
                "model": body.get("model") or "mock-gpt",
                "choices": [
                    {
                        "index": 0,
                        "message": {"role": "assistant", "content": content},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {"prompt_tokens": prompt_tokens, "completion_tokens": completion_tokens},
            }
        )

    # ------------------------------------------------------------------ 工具
    def _json(self, payload: dict[str, Any], status: int = 200) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002 - 基类签名
        if self.server.verbose:  # type: ignore[attr-defined]
            super().log_message(format, *args)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="离线演示用的 OpenAI 兼容假模型")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9911)
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    server.verbose = not args.quiet  # type: ignore[attr-defined]
    print(f"mock LLM 已启动：http://{args.host}:{args.port}/v1  （Ctrl+C 结束）")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n已停止")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
