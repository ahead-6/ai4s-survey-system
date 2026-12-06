"""端到端验证：健康检查 → 计划 → 运行 → 账本 → 导出（默经 Nginx 同源入口）。

用法::

    python scripts/smoke_check.py                                   # 打 8080（Docker/Nginx 默认端口）
    AI4S_BASE=http://127.0.0.1:8090 python scripts/smoke_check.py   # 换端口
    AI4S_BASE=http://127.0.0.1:8010 AI4S_PREFIX=none python ...     # 直连本地 uvicorn（无 /api 前缀）

断言：运行成功、哈希链 OK、导出 zip 含 ``references.ris``、正文含「关键词」、章节编号对齐 1–6。
任一项不满足 → 退出码 1（可直接进 CI）。
"""

import io
import json
import os
import time
import urllib.request
import zipfile

BASE = os.environ.get("AI4S_BASE", "http://127.0.0.1:8080")
#: Nginx 同源入口带 ``/api`` 前缀；直连 uvicorn 时设为 ``none``（空串在 PowerShell 里等于删除变量）
PREFIX = os.environ.get("AI4S_PREFIX", "/api").strip()
if PREFIX.lower() in ("none", "off"):
    PREFIX = ""
TOPIC = os.environ.get("AI4S_TOPIC", "交付自查：智能体思维链压缩综述")
failures: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"   {'[OK]  ' if ok else '[FAIL]'} {name}{(' — ' + detail) if detail else ''}")
    if not ok:
        failures.append(name)


def get(path, raw=False):
    with urllib.request.urlopen(BASE + path, timeout=60) as resp:
        data = resp.read()
        return (resp, data) if raw else json.loads(data)


def post(path, payload):
    body = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        BASE + path, data=body, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=180) as resp:
        return json.loads(resp.read())


print("1) index.html :", len(urllib.request.urlopen(BASE + "/", timeout=30).read()), "bytes")
health = get(PREFIX + "/healthz")
print("2) healthz    :", json.dumps(health, ensure_ascii=False))

plan = post(PREFIX + "/plan", {"topic": TOPIC})
print("3) /plan      :", plan["generator"], "| steps =", len(plan["steps"]))
check("计划步骤 ≥5", len(plan["steps"]) >= 5, f"steps={len(plan['steps'])}")

start = post(PREFIX + "/run/start", {"topic": TOPIC, "interval_ms": 150})
run_id = start["run_id"]
print("4) /run/start :", run_id)

status = None
for _ in range(300):
    rows = get(PREFIX + "/runs")["runs"]
    row = next((r for r in rows if r["run_id"] == run_id), None)
    if row and row["status"] in ("succeeded", "failed", "cancelled"):
        status = row["status"]
        print("5) 运行结果   :", status, "| events =", row["events"])
        break
    time.sleep(0.4)
check("运行成功", status == "succeeded", f"status={status}")

ledger = get(PREFIX + "/ledger/" + run_id)
print(
    "6) 账本       : chain_ok =",
    ledger["chain"]["ok"],
    "| head =",
    ledger["chain"]["head_hash"][:12],
    "| artifacts =",
    len(ledger["artifacts"]),
)
check("哈希链完整", bool(ledger["chain"]["ok"]))

resp, blob = get(PREFIX + "/export?run_id=" + run_id, raw=True)
archive = zipfile.ZipFile(io.BytesIO(blob))
names = archive.namelist()
manifest = json.loads(archive.read("manifest.json"))
print(
    "7) 导出       :",
    len(blob),
    "bytes |",
    len(names),
    "files | manifest.chain_ok =",
    manifest["ledger"]["chain_ok"],
    "| head 一致 =",
    manifest["ledger"]["head_hash"] == ledger["chain"]["head_hash"],
)
check("导出 zip 哈希头与账本一致", manifest["ledger"]["head_hash"] == ledger["chain"]["head_hash"])
check("导出含 references.bib", "references.bib" in names)
check("导出含 references.ris", "references.ris" in names)

draft = archive.read("survey.draft.md").decode("utf-8")
print("8) 正文       :", len(draft), "字符 | 含参考文献表 =", "参考文献" in draft)
check("正文含关键词行", "**关键词：**" in draft)
for chapter in ("## 摘要与关键词", "## 1 引言", "## 2 理论基础", "## 3 国内外研究现状", "## 4 关键技术", "## 5 挑战与趋势", "## 6 结论"):
    check(f"章节标题「{chapter}」", chapter in draft)

if "references.ris" in names:
    ris = archive.read("references.ris").decode("utf-8")
    entries = ris.count("TY  - ")
    print("9) RIS        :", entries, "条 | ER 行 =", ris.count("ER  - "))
    check("RIS 条目数 ≥100", entries >= 100, f"entries={entries}")

print()
if failures:
    print(f"❌ 失败 {len(failures)} 项：", "；".join(failures))
    raise SystemExit(1)
print("✅ 全部检查通过")
