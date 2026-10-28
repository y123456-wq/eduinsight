const fs = require("fs");
const path = require("path");

const DEBUG_URL = "http://127.0.0.1:9224/json/list";
const APP_URL = "http://127.0.0.1:5000";
const OUTPUT_DIR = path.resolve(__dirname, "..", "docs");
const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function connect() {
  let targets = [];
  for (let attempt = 0; attempt < 40; attempt += 1) {
    try {
      targets = await fetch(DEBUG_URL).then((response) => response.json());
      if (targets.length) break;
    } catch {
      await delay(200);
    }
  }
  if (!targets.length) throw new Error("无法连接浏览器调试端口 9224");

  const page = targets.find((target) => target.type === "page") || targets[0];
  const socket = new WebSocket(page.webSocketDebuggerUrl);
  const pending = new Map();
  const events = [];
  let nextId = 1;

  await new Promise((resolve, reject) => {
    socket.addEventListener("open", resolve, { once: true });
    socket.addEventListener("error", reject, { once: true });
  });

  socket.addEventListener("message", (event) => {
    const message = JSON.parse(event.data);
    if (!message.id) {
      events.push(message);
      return;
    }
    if (!pending.has(message.id)) return;
    const { resolve, reject } = pending.get(message.id);
    pending.delete(message.id);
    if (message.error) reject(new Error(message.error.message));
    else resolve(message.result);
  });

  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = nextId++;
    pending.set(id, { resolve, reject });
    socket.send(JSON.stringify({ id, method, params }));
  });

  return { socket, send, events };
}

async function evaluate(send, expression) {
  const result = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
  if (result.exceptionDetails) throw new Error(result.exceptionDetails.exception?.description || result.exceptionDetails.text);
  return result.result.value;
}

async function navigate(send, route) {
  await send("Page.navigate", { url: `${APP_URL}${route}` });
  for (let attempt = 0; attempt < 40; attempt += 1) {
    await delay(200);
    const ready = await evaluate(send, `Boolean(window.currentAnalysis?.summary && document.querySelector('[aria-current="page"]'))`);
    if (ready) return;
  }
  throw new Error(`页面初始化超时：${route}`);
}

async function screenshot(send, filename) {
  const result = await send("Page.captureScreenshot", { format: "png", captureBeyondViewport: false });
  fs.writeFileSync(path.join(OUTPUT_DIR, filename), Buffer.from(result.data, "base64"));
}

async function main() {
  const { socket, send, events } = await connect();
  const pages = ["overview", "charts", "diagnostics", "students", "history", "documents", "reports", "settings", "about"];
  const routes = ["/", "/charts", "/diagnostics", "/students", "/history", "/documents", "/reports", "/settings", "/about"];
  try {
    await send("Page.enable");
    await send("Runtime.enable");
    await send("Log.enable");
    await send("Emulation.setDeviceMetricsOverride", { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });

    const results = [];
    for (let index = 0; index < routes.length; index += 1) {
      await navigate(send, routes[index]);
      results.push(await evaluate(send, `(() => {
        const page = document.body.dataset.page;
        const visible = [...document.querySelectorAll('main > [data-pages]')]
          .filter((node) => getComputedStyle(node).display !== 'none');
        return {
          route: location.pathname,
          page,
          title: document.title,
          activeNav: document.querySelector('[aria-current="page"]')?.dataset.navPage || '',
          visibleSections: visible.length,
          wrongSection: visible.some((node) => !(node.dataset.pages || '').split(' ').includes(page)),
          horizontalOverflow: document.documentElement.scrollWidth > window.innerWidth + 1,
          pageHeading: document.querySelector('.page-context h2')?.textContent || '',
        };
      })()`));
    }

    await navigate(send, "/charts");
    const chartCheck = await evaluate(send, `(() => {
      const canvas = document.querySelector('#mainChart');
      const context = canvas.getContext('2d');
      const pixels = context.getImageData(0, 0, canvas.width, canvas.height).data;
      let colored = 0;
      for (let index = 3; index < pixels.length; index += 40) if (pixels[index] > 0) colored += 1;
      return { width: canvas.width, height: canvas.height, colored };
    })()`);

    await navigate(send, "/");
    const riskCount = await evaluate(send, `(async () => { await loadExampleDataset('risk'); return window.currentAnalysis.summary.riskCount; })()`);
    await navigate(send, "/students");
    const restoredRiskCount = await evaluate(send, `window.currentAnalysis.summary.riskCount`);
    await screenshot(send, "qa_multipage_desktop.png");

    await send("Emulation.setDeviceMetricsOverride", { width: 390, height: 844, deviceScaleFactor: 1, mobile: true });
    await navigate(send, "/");
    const mobile = await evaluate(send, `({
      width: window.innerWidth,
      scrollWidth: document.documentElement.scrollWidth,
      launcherColumns: getComputedStyle(document.querySelector('.feature-launcher-grid')).gridTemplateColumns,
      activeNav: document.querySelector('[aria-current="page"]')?.dataset.navPage || ''
    })`);
    await screenshot(send, "qa_multipage_mobile.png");

    const runtimeErrors = events.filter((event) => event.method === "Runtime.exceptionThrown" || event.method === "Log.entryAdded" && event.params.entry.level === "error");
    const validPages = results.every((item, index) => item.page === pages[index] && item.activeNav === pages[index] && !item.wrongSection && !item.horizontalOverflow && item.visibleSections > 0);
    const valid = validPages && chartCheck.width > 0 && chartCheck.height > 0 && chartCheck.colored > 100 && riskCount === restoredRiskCount && mobile.scrollWidth <= mobile.width + 1 && runtimeErrors.length === 0;
    console.log(JSON.stringify({ results, chartCheck, riskCount, restoredRiskCount, mobile, runtimeErrors: runtimeErrors.length, valid }, null, 2));
    if (!valid) process.exitCode = 1;
  } finally {
    socket.close();
  }
}

main().catch((error) => {
  console.error(error.stack || error.message);
  process.exitCode = 1;
});
