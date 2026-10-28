const DEBUG_URL = "http://127.0.0.1:9223/json/list";
const APP_URL = "http://127.0.0.1:5050/";

const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

async function connect() {
  let targets = [];
  for (let attempt = 0; attempt < 30; attempt += 1) {
    try {
      targets = await fetch(DEBUG_URL).then((response) => response.json());
      if (targets.length) break;
    } catch {
      await delay(200);
    }
  }
  if (!targets.length) throw new Error("无法连接 Edge 调试端口");

  const page = targets.find((target) => target.type === "page") || targets[0];
  const socket = new WebSocket(page.webSocketDebuggerUrl);
  const pending = new Map();
  let nextId = 1;

  await new Promise((resolve, reject) => {
    socket.addEventListener("open", resolve, { once: true });
    socket.addEventListener("error", reject, { once: true });
  });

  socket.addEventListener("message", (event) => {
    const message = JSON.parse(event.data);
    if (!message.id || !pending.has(message.id)) return;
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

  return { socket, send };
}

async function main() {
  const { socket, send } = await connect();
  try {
    await send("Page.enable");
    await send("Runtime.enable");
    await send("Page.navigate", { url: APP_URL });
    await delay(3500);

    const expression = `
      (async () => {
        const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
        const view = document.querySelector('[data-chart-view="subjectBox"]');
        if (view) view.click();
        const gauge = document.querySelector('[data-chart-type="gauge"]');
        const box = document.querySelector('[data-chart-type="box"]');
        if (!gauge || !box) throw new Error('未找到仪表盘或箱线图按钮');
        const sizes = [];
        for (let index = 0; index < 10; index += 1) {
          gauge.click();
          await wait(80);
          box.click();
          await wait(80);
          const canvas = document.querySelector('#mainChart');
          sizes.push({
            width: canvas.width,
            height: canvas.height,
            clientWidth: canvas.clientWidth,
            clientHeight: canvas.clientHeight,
            rectWidth: Math.round(canvas.getBoundingClientRect().width),
          });
        }
        const firstStudent = window.currentAnalysis.students[0];
        document.querySelector('#privacyExport').checked = true;
        document.querySelectorAll('#exportOptions input').forEach((input) => {
          input.checked = ['students', 'risks', 'report'].includes(input.value);
        });
        const privateCsv = buildStudentCsvExport(window.currentAnalysis);
        const privateJson = buildSelectedJsonExport(window.currentAnalysis);
        return {
          sizes,
          viewportWidth: window.innerWidth,
          bodyWidth: document.body.scrollWidth,
          title: document.title,
          tierCount: document.querySelectorAll('.tier-card').length,
          weeklyCount: document.querySelectorAll('.weekly-step').length,
          privacyCsvOk: privateCsv.includes('ID-0001') && privateCsv.includes('学生001') && !privateCsv.includes(firstStudent.studentId) && !privateCsv.includes(firstStudent.name),
          privacyJsonOk: privateJson.includes('ID-0001') && privateJson.includes('学生001') && !privateJson.includes(firstStudent.studentId) && !privateJson.includes(firstStudent.name),
        };
      })()
    `;
    const evaluation = await send("Runtime.evaluate", {
      expression,
      awaitPromise: true,
      returnByValue: true,
    });
    if (evaluation.exceptionDetails) throw new Error(evaluation.exceptionDetails.text);
    const result = evaluation.result.value;
    const widths = result.sizes.map((item) => item.rectWidth);
    const stable = Math.max(...widths) - Math.min(...widths) <= 2;
    const valid = stable && result.tierCount === 3 && result.weeklyCount === 6 && result.privacyCsvOk && result.privacyJsonOk;
    console.log(JSON.stringify({ ...result, stable }, null, 2));
    if (!valid) process.exitCode = 1;
  } finally {
    socket.close();
  }
}

main().catch((error) => {
  console.error(error.stack || error.message);
  process.exitCode = 1;
});
