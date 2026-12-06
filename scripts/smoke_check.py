"""端到端验证（当前时刻，经 Nginx 同源入口）：健康检查 → 计划 → 运行 → 账本 → 导出。"""

import io
import json
import time
import urllib.request
import zipfile

BASE = "http://127.0.0.1:8090"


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
print("2) healthz    :", json.dumps(get("/api/healthz"), ensure_ascii=False))

plan = post("/api/plan", {"topic": "交付自查：智能体思维链压缩综述"})
print("3) /plan      :", plan["generator"], "| steps =", len(plan["steps"]))

start = post("/api/run/start", {"topic": "交付自查：智能体思维链压缩综述", "interval_ms": 150})
run_id = start["run_id"]
print("4) /run/start :", run_id)

status = None
for _ in range(300):
    rows = get("/api/runs")["runs"]
    row = next((r for r in rows if r["run_id"] == run_id), None)
    if row and row["status"] in ("succeeded", "failed", "cancelled"):
        status = row["status"]
        print("5) 运行结果   :", status, "| events =", row["events"])
        break
    time.sleep(0.4)

ledger = get("/api/ledger/" + run_id)
print("6) 账本       : chain_ok =", ledger["chain"]["ok"], "| head =", ledger["chain"]["head_hash"][:12],
      "| artifacts =", len(ledger["artifacts"]))

resp, blob = get("/api/export?run_id=" + run_id, raw=True)
archive = zipfile.ZipFile(io.BytesIO(blob))
manifest = json.loads(archive.read("manifest.json"))
print("7) 导出       :", len(blob), "bytes |", len(archive.namelist()), "files |",
      "manifest.chain_ok =", manifest["ledger"]["chain_ok"], "| head 一致 =",
      manifest["ledger"]["head_hash"] == ledger["chain"]["head_hash"])

draft = archive.read("survey.draft.md").decode("utf-8")
print("8) 正文       :", len(draft), "字符 |", draft.count("["), "个引用标记附近 | 含参考文献表 =", "参考文献" in draft)
