// 验收截图脚本：用 CDP 驱动 headless Chrome，跑一遍真实的「计划审批 → 事件流滚动」流程并截图。
//
// 用法（前端 dev server 已在 5173、后端在 8000）：
//   node scripts/capture-step4.mjs
// 可选环境变量：APP_URL / CDP_PORT / OUT_DIR / CHROME_PATH
//
// 依赖：Node 22+ 内置的 fetch 与 WebSocket；不需要 puppeteer。

import { spawn } from "node:child_process";
import { existsSync, writeFileSync } from "node:fs";

const PORT = process.env.CDP_PORT ?? "9333";
const APP_URL = process.env.APP_URL ?? "http://127.0.0.1:5173/";
const OUT_DIR = process.env.OUT_DIR ?? "docs";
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
    "--window-size=1680,1000",
    "--hide-scrollbars",
    "--no-first-run",
    "--no-default-browser-check",
    "--disable-gpu",
    `--user-data-dir=${process.env.TEMP ?? "/tmp"}/ai4s/chrome-step4`,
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

try {
  await send("Page.enable");
  await send("Runtime.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: 1680, height: 1000, deviceScaleFactor: 1, mobile: false });

  // 1. 打开 Timeline Tab（hash 深链接，右栏直接落到事件流）
  await send("Page.navigate", { url: `${APP_URL}#timeline` });
  await sleep(3500);

  const health = await evaluate(`(async () => {
    const response = await fetch('http://127.0.0.1:8000/healthz');
    return response.ok ? await response.json() : { status: 'down' };
  })()`);
  console.log("backend:", JSON.stringify(health));

  const before = await evaluate(`({
    timelineItems: document.querySelectorAll('ol li').length,
    banner: [...document.querySelectorAll('span')].find((node) => node.textContent?.includes('事件流'))?.textContent ?? null,
  })`);
  console.log("点击前:", JSON.stringify(before));

  // 2. 点「计划审批」→ POST /run/start → WS 逐条推送
  const clicked = await evaluate(`(() => {
    const button = [...document.querySelectorAll('button')].find((element) => element.textContent.includes('计划审批'));
    if (!button) return 'button-not-found';
    button.click();
    return 'clicked';
  })()`);
  console.log("审批按钮:", clicked);

  await sleep(4200);
  await shot("frontend-step4");

  // 3. 等运行收尾：只做断言，不再多存截图（docs 只保留一张主图）
  await sleep(9500);
  const after = await evaluate(`({
    timelineItems: document.querySelectorAll('ol li').length,
    seq: [...document.querySelectorAll('span')].map((node) => node.textContent).find((text) => text?.startsWith('seq ')) ?? null,
    running: document.body.textContent.includes('停止运行'),
    done: document.body.textContent.includes('已完成'),
    artifacts: document.body.textContent.includes('survey.draft'),
  })`);
  console.log("点击后:", JSON.stringify(after));

  // 4. Artifact Tab：产物由 artifact.created 事件派生（断言用，不截图）
  await evaluate(`window.location.hash = '#artifact'`);
  await sleep(900);
  const artifacts = await evaluate(`document.querySelectorAll('article').length`);
  console.log("artifact 卡片数量:", artifacts);
} finally {
  ws.close();
  chrome.kill();
}
