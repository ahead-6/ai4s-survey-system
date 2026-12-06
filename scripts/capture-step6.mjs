// 验收截图脚本（step 6）：用 CDP 驱动 headless Chrome，**真的点一次「计划审批」**，
// 让 PlanningMasterAgent 跑完 5 步（写账本 → WS 推送 → 前端更新），然后截两张图。
//
// 用法（前端 dev server 在 5173、后端在 8000）：
//   node scripts/capture-step6.mjs
// 可选环境变量：APP_URL / CDP_PORT / OUT_DIR / CHROME_PATH / RUN_TIMEOUT_MS
//
// 依赖：Node 22+ 内置的 fetch 与 WebSocket；不需要 puppeteer。
// 与 capture-step4.mjs 的区别：不再靠固定 sleep 猜进度，而是轮询页面状态，
// 等「全部完成」出现后才收尾截图（step 6 一次运行约 20 秒，比模拟器长）。

import { spawn } from "node:child_process";
import { existsSync, writeFileSync } from "node:fs";

const PORT = process.env.CDP_PORT ?? "9333";
const APP_URL = process.env.APP_URL ?? "http://127.0.0.1:5173/";
const OUT_DIR = process.env.OUT_DIR ?? "docs";
const RUN_TIMEOUT_MS = Number(process.env.RUN_TIMEOUT_MS ?? 90_000);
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
    `--user-data-dir=${process.env.TEMP ?? "/tmp"}/ai4s/chrome-step6`,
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

/** 读页面上的关键状态：进度、是否有「运行中/全部完成」、产物卡数量、最后一条 Timeline 摘要。 */
function snapshotExpression() {
  return `(() => {
    const text = document.body.textContent ?? '';
    const badge = /(\\d+)\\/(\\d+)/.exec(text);
    return {
      progress: badge ? badge[0] : null,
      allDone: text.includes('全部完成'),
      running: text.includes('停止运行'),
      artifacts: document.querySelectorAll('article').length,
      hasV2: text.includes('v2'),
      footer: text.includes('step6'),
    };
  })()`;
}

try {
  await send("Page.enable");
  await send("Runtime.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });

  await send("Page.navigate", { url: APP_URL });
  await sleep(4000);

  const health = await evaluate(`(async () => {
    const response = await fetch('http://127.0.0.1:8000/healthz');
    return response.ok ? await response.json() : { status: 'down' };
  })()`);
  console.log("backend:", JSON.stringify(health));
  console.log("点击前:", JSON.stringify(await evaluate(snapshotExpression())));

  const clicked = await evaluate(`(() => {
    const label = (element) => element.textContent ?? '';
    const button = [...document.querySelectorAll('button')].find(
      (element) => label(element).includes('计划审批') || label(element).includes('再次运行'),
    );
    if (!button) return 'button-not-found';
    button.click();
    return 'clicked';
  })()`);
  console.log("审批按钮:", clicked);
  if (clicked !== "clicked") throw new Error("页面上找不到「计划审批 / 再次运行」按钮");

  // 运行中：轮询页面状态。注意页面加载时可能已是上一轮「5/5 全部完成」的还原态，
  // 所以必须先看到进度掉下来（或按钮变成「停止运行」）才认为本轮真的开始了。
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
    if (!midway && sawRunning && state.progress && /^[1-4]\/5$/.test(state.progress)) {
      await shot("frontend-step6-running");
      console.log("运行中:", JSON.stringify(state));
      midway = true;
    }
    if (sawRunning && state.progress === "5/5" && state.allDone && !state.running) {
      await sleep(1500); // 让最后几条事件滚进 Timeline
      await shot("frontend-step6");
      console.log("完成:", JSON.stringify(await evaluate(snapshotExpression())));
      break;
    }
    await sleep(150);
  }

  const ledger = await evaluate(`(async () => {
    const runs = await (await fetch('http://127.0.0.1:8000/runs')).json();
    const runId = runs.runs?.[0]?.run_id;
    if (!runId) return { error: 'no-run' };
    const report = await (await fetch('http://127.0.0.1:8000/ledger/' + runId)).json();
    return {
      run_id: runId,
      events: report.chain.events,
      chain_ok: report.chain.ok,
      head: report.chain.head_hash.slice(0, 12),
      artifacts: report.artifacts.length,
      draft_versions: report.artifacts.filter((item) => item.kind === 'survey.draft').map((item) => item.version),
    };
  })()`);
  console.log("账本核对:", JSON.stringify(ledger));
} finally {
  ws.close();
  chrome.kill();
}
