// 验收截图脚本（step 7）：CDP 驱动 headless Chrome，走完**用户真实操作路径**：
//   输入需求 → POST /plan（带 localStorage 里的 LLM 配置）→ 出现「计划审批」
//   → 点审批 → POST /run/start → 5 步跑完 → 截图
//
// 用法（前端 5173、后端 8000、可选 mock LLM 9911）：
//   node scripts/capture-step7.mjs
//   MOCK_LLM=1 node scripts/capture-step7.mjs        # 注入 mock 模型配置（需要 mock 服务在跑）
// 可选环境变量：APP_URL / CDP_PORT / OUT_DIR / CHROME_PATH / RUN_TIMEOUT_MS / MOCK_LLM
//
// 产出：frontend-step7-idle.png / frontend-step7-settings.png / frontend-step7.png

import { spawn } from "node:child_process";
import { existsSync, writeFileSync } from "node:fs";

const PORT = process.env.CDP_PORT ?? "9333";
const APP_URL = process.env.APP_URL ?? "http://127.0.0.1:5173/";
const OUT_DIR = process.env.OUT_DIR ?? "docs";
const RUN_TIMEOUT_MS = Number(process.env.RUN_TIMEOUT_MS ?? 180_000);
const USE_MOCK = (process.env.MOCK_LLM ?? "1") !== "0";
// 后端在容器里时用 host.docker.internal 才能访问宿主机的 mock 服务
const MOCK_BASE = process.env.MOCK_BASE ?? "http://127.0.0.1:9911/v1";
const CHROME =
  process.env.CHROME_PATH ??
  ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe"].find(
    (candidate) => existsSync(candidate),
  );

if (!CHROME) {
  console.error("找不到 Chrome，请设置 CHROME_PATH");
  process.exit(1);
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

const chrome = spawn(
  CHROME,
  [
    "--headless=new",
    `--remote-debugging-port=${PORT}`,
    "--window-size=1600,1000",
    "--hide-scrollbars",
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-gpu",
    `--user-data-dir=${process.env.TEMP ?? "/tmp"}/ai4s/chrome-step7`,
    "about:blank",
  ],
  { stdio: "ignore" },
);

async function pageTarget() {
  for (let attempt = 0; attempt < 60; attempt += 1) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      const page = list.find((item) => item.type === "page");
      if (page) return page;
    } catch {
      /* Chrome 还没就绪 */
    }
    await sleep(250);
  }
  throw new Error("找不到 Chrome page target");
}

const target = await pageTarget();
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((resolve, reject) => {
  ws.onopen = resolve;
  ws.onerror = reject;
});

let nextId = 1;
const pending = new Map();
ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  const resolver = message.id ? pending.get(message.id) : undefined;
  if (resolver) {
    pending.delete(message.id);
    resolver(message);
  }
};

function send(method, params = {}) {
  const id = nextId++;
  return new Promise((resolve, reject) => {
    pending.set(id, (message) =>
      message.error ? reject(new Error(`${method}: ${message.error.message}`)) : resolve(message.result),
    );
    ws.send(JSON.stringify({ id, method, params }));
  });
}

async function evaluate(expression) {
  const result = await send("Runtime.evaluate", { expression, returnByValue: true, awaitPromise: true });
  return result.result?.value;
}

async function shot(name) {
  const { data } = await send("Page.captureScreenshot", { format: "png", captureBeyondViewport: false });
  writeFileSync(`${OUT_DIR}/${name}.png`, Buffer.from(data, "base64"));
  console.log(`saved ${OUT_DIR}/${name}.png`);
}

/** 页面关键状态：主按钮文案、进度、产物卡数、时间线条数、模型徽标。 */
function snapshotExpression() {
  return `(() => {
    const text = document.body.textContent ?? '';
    const badge = /([0-5])\\/5(?!\\d)/.exec(text);
    const buttons = [...document.querySelectorAll('button')];
    const primary = buttons.find((b) => /计划审批|再次运行|停止运行|规划中|等待需求/.test(b.textContent ?? ''));
    return {
      progress: badge ? badge[1] + '/5' : null,
      allDone: text.includes('全部完成'),
      running: text.includes('停止运行'),
      artifacts: document.querySelectorAll('article').length,
      primary: primary ? (primary.textContent ?? '').trim() : null,
      modelBadge: /LLM · [^\\s]+|模板模式/.exec(text)?.[0] ?? null,
      timeline: (text.match(/Timeline\\s*(\\d+)/) ?? [])[1] ?? null,
      footer: text.includes('step7'),
    };
  })()`;
}

/** 点一个文案匹配的按钮（可排除 disabled）。 */
function clickButton(pattern, { requireEnabled = true } = {}) {
  return evaluate(`(() => {
    const button = [...document.querySelectorAll('button')].find((element) =>
      new RegExp(${JSON.stringify(pattern)}).test(element.textContent ?? ''),
    );
    if (!button) return 'not-found';
    if (${requireEnabled} && button.disabled) return 'disabled';
    button.click();
    return 'clicked';
  })()`);
}

try {
  await send("Page.enable");
  await send("Runtime.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });

  await send("Page.navigate", { url: APP_URL });
  await sleep(2500);

  // 1) 注入模型配置（模拟用户在「模型设置」里保存过），然后刷新让客户端读到
  if (USE_MOCK) {
    await evaluate(`(() => {
      localStorage.setItem('ai4s.llm.config', JSON.stringify({
        api_base: ${JSON.stringify(MOCK_BASE)},
        api_key: 'mock-key',
        model: 'mock-gpt',
      }));
      return 'ok';
    })()`);
    await send("Page.navigate", { url: APP_URL });
    await sleep(3000);
  }

  const health = await evaluate(`(async () => (await fetch('http://127.0.0.1:8000/healthz')).json())()`);
  console.log("backend:", JSON.stringify(health));
  console.log("初始:", JSON.stringify(await evaluate(snapshotExpression())));
  await shot("frontend-step7-idle");

  // 2) 打开「模型设置」弹窗截一张，再关掉
  console.log("打开设置:", await clickButton("模型设置", { requireEnabled: false }));
  await sleep(700);
  await shot("frontend-step7-settings");
  await evaluate(`(() => { document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); return 'esc'; })()`);
  await sleep(400);

  // 3) 输入需求 → 发送（触发 POST /plan）
  const requirement = "帮我写一篇《智能体思维链压缩》方向的综述，不少于 5 页、200 篇参考文献，先出计划和提纲。";
  const typed = await evaluate(`(() => {
    const field = document.querySelector('textarea');
    if (!field) return 'no-textarea';
    const setter = Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set;
    setter.call(field, ${JSON.stringify(requirement)});
    field.dispatchEvent(new Event('input', { bubbles: true }));
    return 'typed';
  })()`);
  console.log("输入需求:", typed);
  await sleep(300);
  console.log("发送:", await clickButton("发送"));

  // 4) 等「计划审批」可点（规划中按钮是「规划中…」）
  let planned = null;
  for (let attempt = 0; attempt < 200; attempt += 1) {
    planned = await evaluate(snapshotExpression());
    if (planned.primary && planned.primary.includes("计划审批") && !planned.running) break;
    if (planned.primary && planned.primary.includes("再次运行")) break; // 意外走了旧态
    await sleep(250);
  }
  console.log("规划完成:", JSON.stringify(planned));
  const planText = await evaluate(`(() => {
    const text = document.body.textContent ?? '';
    const llm = /LLM 生成 · [A-Za-z0-9._-]+/.exec(text);
    const tpl = /规则模板 · \\d+ 步/.exec(text);
    return { generator: llm ? llm[0] : tpl ? tpl[0] : null };
  })()`);
  console.log("计划来源:", JSON.stringify(planText));

  // 5) 审批 → 真实编排
  console.log("审批:", await clickButton("计划审批"));
  const started = Date.now();
  let sawRunning = false;
  let midway = false;
  while (Date.now() - started < RUN_TIMEOUT_MS) {
    const state = await evaluate(snapshotExpression());
    const dropped = Boolean(state.progress && state.progress !== "5/5");
    if (!sawRunning && (state.running || dropped)) {
      sawRunning = true;
      console.log("已开始:", JSON.stringify(state));
    }
    if (!midway && sawRunning && state.progress && /^[2-4]\/5$/.test(state.progress)) {
      await shot("frontend-step7-running");
      midway = true;
    }
    if (sawRunning && (String(state.primary ?? "").includes("再次运行") || (state.progress === "5/5" && state.allDone))) {
      await sleep(1800);
      await shot("frontend-step7");
      console.log("完成:", JSON.stringify(await evaluate(snapshotExpression())));
      break;
    }
    await sleep(200);
  }

  // 6) 账本 + 导出链路核对
  const ledger = await evaluate(`(async () => {
    const runs = await (await fetch('http://127.0.0.1:8000/runs')).json();
    const runId = runs.runs?.[0]?.run_id;
    if (!runId) return { error: 'no-run' };
    const report = await (await fetch('http://127.0.0.1:8000/ledger/' + runId)).json();
    const exportResponse = await fetch('http://127.0.0.1:8000/export?run_id=' + runId);
    const blob = await exportResponse.blob();
    return {
      run_id: runId,
      events: report.chain.events,
      chain_ok: report.chain.ok,
      head: report.chain.head_hash.slice(0, 12),
      model_calls: report.events.filter((e) => e.event_type === 'model.called').length,
      artifacts: report.artifacts.length,
      draft_versions: report.artifacts.filter((i) => i.kind === 'survey.draft').map((i) => i.version),
      export_bytes: blob.size,
      export_type: exportResponse.headers.get('Content-Type'),
    };
  })()`);
  console.log("账本核对:", JSON.stringify(ledger));

  // 7) 「再次运行」清空状态：主按钮应回到「等待需求」
  console.log("再次运行:", await clickButton("再次运行"));
  await sleep(1500);
  console.log("清空后:", JSON.stringify(await evaluate(snapshotExpression())));
} finally {
  ws.close();
  chrome.kill();
}
