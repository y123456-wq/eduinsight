const metrics = [
  ["学生人数", "studentCount"],
  ["班级数量", "classCount"],
  ["科目数量", "subjectCount"],
  ["总体均分", "overallAverage"],
  ["第一名", "topStudent"],
  ["高风险", "highRiskCount"],
];

const riskText = {
  low: "低风险",
  medium: "中风险",
  high: "高风险",
};

const chartViewNames = {
  subjectAverage: "科目均分",
  subjectPassRate: "科目及格率",
  subjectExcellentRate: "科目优秀率",
  subjectMax: "科目最高分",
  subjectMin: "科目最低分",
  subjectRange: "科目极差",
  subjectQuality: "科目质量",
  subjectBox: "科目箱线",
  subjectGapFromAverage: "科目偏离",
  subjectScatter: "科目散点",
  classAverage: "班级均分",
  classPassRate: "班级及格率",
  classStudentCount: "班级人数",
  classQuality: "班级质量",
  classSubjectHeatmap: "班科热力",
  classSpread: "班级跨度",
  classScatter: "班级气泡",
  scoreDistribution: "分数分布",
  riskPie: "风险结构",
  topStudents: "前十名",
  topBottomStudents: "头尾对比",
  overallGauge: "总体仪表",
  classRisk: "班级风险",
};

const chartColors = ["#3467d6", "#21806a", "#b36b00", "#b43b3b", "#6a5acd", "#607d8b", "#009688", "#d06224"];
const workspaceStateKey = "eduInsightWorkspaceState";

function persistWorkspaceState(analysis) {
  if (!analysis?.summary) return;
  try {
    sessionStorage.setItem(workspaceStateKey, JSON.stringify({
      analysis,
      datasetName: window.datasetName || analysis.datasetName || "默认样例数据",
      selectedSubjects: window.selectedSubjects || [],
    }));
  } catch {
    // Very large generated datasets may exceed browser storage; the current page still works normally.
  }
}

function restoreWorkspaceState() {
  try {
    const saved = JSON.parse(sessionStorage.getItem(workspaceStateKey) || "null");
    return saved?.analysis?.summary ? saved : null;
  } catch {
    sessionStorage.removeItem(workspaceStateKey);
    return null;
  }
}

function initializePageNavigation() {
  const currentPage = document.body.dataset.page || "overview";
  document.querySelector(`[data-nav-page="${currentPage}"]`)?.setAttribute("aria-current", "page");
}

const defaultComponents = [
  { name: "平时分", weight: 20 },
  { name: "作业分", weight: 20 },
  { name: "期中考", weight: 20 },
  { name: "期末考", weight: 40 },
];

const defaultUiSettings = {
  language: "zh-CN",
  headerColor: "#1f4f5f",
  blueColor: "#3467d6",
  greenColor: "#21806a",
  bgColor: "#f4f7f8",
  width: "1320px",
  density: "normal",
  radius: 8,
  chartHeight: 360,
  hiddenModules: [],
};

const i18n = {
  en: {
    "学生人数": "Students",
    "班级数量": "Classes",
    "科目数量": "Courses",
    "总体均分": "Average",
    "第一名": "Top Student",
    "高风险": "High Risk",
    "低风险": "Low risk",
    "中风险": "Medium risk",
    "高风险": "High risk",
    "总览": "Overview",
    "新手引导": "Help",
    "历史记录": "History",
    "配置中心": "Settings",
    "界面设置": "UI Settings",
    "班级分析": "Class Analysis",
    "科目分析": "Course Analysis",
    "学生画像": "Student Profile",
    "预警中心": "Alerts",
    "报告中心": "Reports",
    "项目说明": "About",
    "Python 程序设计实践 · 零第三方依赖": "Python Practice · Zero Third-party Dependencies",
    "EduInsight 学情诊断工作台": "EduInsight Learning Analytics Workbench",
    "从成绩 CSV 到班级诊断、学生画像、学情预警和教学报告的完整闭环。": "A complete workflow from CSV grades to class diagnosis, profiles, alerts, and reports.",
    "一键演示": "Demo",
    "上传成绩": "Upload CSV",
    "导出报告": "Export",
    "更多": "More",
    "分析上传文件": "Analyze Upload",
    "下载模板": "Template",
    "复制报告": "Copy Report",
    "打印报告": "Print",
    "高亮讲解": "Highlight Demo",
    "当前数据集": "Dataset",
    "默认样例数据": "Default Sample",
    "分析链路": "Workflow",
    "导入 → 统计 → 诊断 → 建议 → 报告": "Import → Stats → Diagnosis → Advice → Report",
    "课程要求": "Course Requirements",
    "源码可运行 · 功能完整 · 资料完整": "Runnable · Complete · Documented",
    "历史记录中心": "History Center",
    "保存当前分析": "Save Current Analysis",
    "清空历史": "Clear History",
    "历史列表": "History List",
    "对比分析": "Comparison",
    "基准记录": "Base",
    "对比记录": "Target",
    "主题颜色": "Theme Colors",
    "顶部主色": "Header",
    "按钮蓝色": "Button Blue",
    "强调绿色": "Accent Green",
    "页面背景": "Background",
    "布局外观": "Layout",
    "界面语言": "Language",
    "页面宽度": "Page Width",
    "布局密度": "Density",
    "卡片圆角": "Card Radius",
    "图表高度": "Chart Height",
    "显示模块": "Visible Modules",
    "保存界面": "Save UI",
    "恢复默认": "Reset",
    "演示场景": "Demo Scenarios",
    "图表中心": "Chart Center",
    "图表类型": "Chart Type",
    "分析维度": "Dimension",
    "柱状图": "Column",
    "条形图": "Bar",
    "折线图": "Line",
    "饼图": "Pie",
    "雷达图": "Radar",
    "科目均分": "Course Avg",
    "科目及格率": "Pass Rate",
    "科目优秀率": "Excellent Rate",
    "科目最高分": "Max Score",
    "科目最低分": "Min Score",
    "班级均分": "Class Avg",
    "班级及格率": "Class Pass",
    "班级人数": "Class Size",
    "分数分布": "Distribution",
    "风险结构": "Risk Mix",
    "前十名": "Top 10",
    "班级风险": "Class Risk",
  },
  "zh-TW": {
    "学生人数": "學生人數",
    "班级数量": "班級數量",
    "科目数量": "科目數量",
    "总体均分": "總體均分",
    "第一名": "第一名",
    "高风险": "高風險",
    "低风险": "低風險",
    "中风险": "中風險",
    "总览": "總覽",
    "新手引导": "新手引導",
    "历史记录": "歷史記錄",
    "配置中心": "配置中心",
    "界面设置": "介面設定",
    "班级分析": "班級分析",
    "科目分析": "科目分析",
    "学生画像": "學生畫像",
    "预警中心": "預警中心",
    "报告中心": "報告中心",
    "项目说明": "專案說明",
    "Python 程序设计实践 · 零第三方依赖": "Python 程式設計實踐 · 零第三方依賴",
    "EduInsight 学情诊断工作台": "EduInsight 學情診斷工作台",
    "从成绩 CSV 到班级诊断、学生画像、学情预警和教学报告的完整闭环。": "從成績 CSV 到班級診斷、學生畫像、學情預警和教學報告的完整閉環。",
    "一键演示": "一鍵演示",
    "上传成绩": "上傳成績",
    "导出报告": "匯出報告",
    "更多": "更多",
    "分析上传文件": "分析上傳檔案",
    "下载模板": "下載模板",
    "复制报告": "複製報告",
    "打印报告": "列印報告",
    "高亮讲解": "高亮講解",
    "当前数据集": "目前資料集",
    "默认样例数据": "預設範例資料",
    "分析链路": "分析鏈路",
    "导入 → 统计 → 诊断 → 建议 → 报告": "匯入 → 統計 → 診斷 → 建議 → 報告",
    "课程要求": "課程要求",
    "源码可运行 · 功能完整 · 资料完整": "原始碼可執行 · 功能完整 · 資料完整",
    "历史记录中心": "歷史記錄中心",
    "保存当前分析": "儲存目前分析",
    "清空历史": "清空歷史",
    "历史列表": "歷史列表",
    "对比分析": "對比分析",
    "基准记录": "基準記錄",
    "对比记录": "對比記錄",
    "主题颜色": "主題顏色",
    "顶部主色": "頂部主色",
    "按钮蓝色": "按鈕藍色",
    "强调绿色": "強調綠色",
    "页面背景": "頁面背景",
    "布局外观": "佈局外觀",
    "界面语言": "介面語言",
    "页面宽度": "頁面寬度",
    "布局密度": "佈局密度",
    "卡片圆角": "卡片圓角",
    "图表高度": "圖表高度",
    "显示模块": "顯示模組",
    "保存界面": "儲存介面",
    "恢复默认": "恢復預設",
    "演示场景": "演示場景",
    "图表中心": "圖表中心",
    "图表类型": "圖表類型",
    "分析维度": "分析維度",
    "柱状图": "柱狀圖",
    "条形图": "條形圖",
    "折线图": "折線圖",
    "饼图": "圓餅圖",
    "雷达图": "雷達圖",
    "科目均分": "科目均分",
    "科目及格率": "科目及格率",
    "科目优秀率": "科目優秀率",
    "科目最高分": "科目最高分",
    "科目最低分": "科目最低分",
    "班级均分": "班級均分",
    "班级及格率": "班級及格率",
    "班级人数": "班級人數",
    "分数分布": "分數分布",
    "风险结构": "風險結構",
    "前十名": "前十名",
    "班级风险": "班級風險",
  },
};

const rulePresets = {
  default: { passLine: 60, watchLine: 75, excellentLine: 85, highRiskAverage: 65, imbalanceLine: 25 },
  strict: { passLine: 70, watchLine: 80, excellentLine: 90, highRiskAverage: 70, imbalanceLine: 20 },
  lenient: { passLine: 50, watchLine: 65, excellentLine: 80, highRiskAverage: 55, imbalanceLine: 30 },
};

const uiModuleNames = {
  "data-check": "数据检查",
  help: "新手引导",
  history: "历史记录",
  config: "配置中心",
  innovation: "智能洞察",
  tiers: "分层教学",
  charts: "图表中心",
  "charts-extra": "基础图表",
  actions: "行动建议",
  classes: "班级分析",
  subjects: "科目分析",
  honor: "优秀与帮扶",
  profiles: "学生画像",
  risks: "预警中心",
  qa: "文档问答",
  table: "排行榜与样例",
  report: "报告中心",
  project: "项目说明",
};

const historyStorageKey = "eduInsightHistory";
const reportTemplateKey = "eduInsightReportTemplate";
const docStorageKey = "eduInsightDocs";
const qaHistoryKey = "eduInsightQaHistory";

function t(text) {
  const language = window.uiSettings?.language || defaultUiSettings.language;
  return i18n[language]?.[text] || text;
}

function translateStaticPage() {
  const language = window.uiSettings?.language || defaultUiSettings.language;
  document.documentElement.lang = language;
  const dictionary = i18n[language] || {};
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  nodes.forEach((node) => {
    const trimmed = node.nodeValue.trim();
    if (!trimmed) return;
    if (!node.__i18nSource) node.__i18nSource = trimmed;
    const translated = language === "zh-CN" ? node.__i18nSource : dictionary[node.__i18nSource] || node.__i18nSource;
    if (trimmed !== translated) {
      node.nodeValue = node.nodeValue.replace(trimmed, translated);
    }
  });
}

function renderAll(analysis) {
  window.subjects = analysis.subjectNames || analysis.subjects.map((item) => item.subject);
  if (!window.selectedSubjects || !window.selectedSubjects.length) {
    window.selectedSubjects = [...window.subjects];
  }
  window.selectedSubjects = window.selectedSubjects.filter((subject) => window.subjects.includes(subject));
  if (!window.selectedSubjects.length) window.selectedSubjects = [...window.subjects];
  applyUiSettings(window.uiSettings || defaultUiSettings);
  renderMetrics(analysis.summary);
  renderSubjectPicker();
  renderComponentEditor();
  renderChartViewPicker();
  renderExportOptions();
  renderStudentTableHeader();
  renderDatasetStrip(analysis);
  renderStatusRibbon(analysis);
  renderDataCheck(analysis);
  renderInsightStrip(analysis);
  renderInnovationLab(analysis.innovationLab);
  renderLearningTiers(analysis.learningTiers, analysis.weeklyIntervention);
  renderScaleNote(analysis);
  renderComponentNote(analysis.scoreComponentInfo);
  renderMainChart();
  renderSubjectChart(analysis.subjects);
  renderClassChart(analysis.classes);
  renderDistributionChart(analysis.distribution);
  renderTeacherActions(analysis.teacherActions);
  renderClassDiagnostics(analysis.classDiagnostics);
  renderSubjectDiagnostics(analysis.subjectDiagnostics);
  renderHonorRoll(analysis.honorRoll);
  renderImprovementTargets(analysis.improvementTargets);
  renderProfileSelector(analysis.profiles);
  renderRiskFilters(analysis);
  renderRisks(analysis.risks);
  renderStudents(analysis.students);
  renderReportPreview(analysis);
  renderHistoryCenter();
  renderDocCenter();
  renderDemoGuideHints();
  translateStaticPage();
  persistWorkspaceState(analysis);
}

function renderDatasetStrip(analysis) {
  document.querySelector("#datasetName").textContent = analysis.datasetName || window.datasetName || "默认样例数据";
  document.documentElement.style.setProperty("--risk-count", analysis.summary.riskCount);
}

function renderStatusRibbon(analysis) {
  const root = document.querySelector("#statusRibbon");
  if (!root) return;
  const riskRate = analysis.summary.studentCount ? Math.round((analysis.summary.riskCount / analysis.summary.studentCount) * 100) : 0;
  const level = riskRate >= 35 ? "高风险关注" : riskRate >= 18 ? "中等关注" : "整体平稳";
  root.innerHTML = `
    <section><span>分析时间</span><strong>${new Date().toLocaleTimeString()}</strong></section>
    <section><span>样本规模</span><strong>${analysis.summary.studentCount} 人 / ${analysis.summary.classCount} 班 / ${analysis.summary.subjectCount} 科</strong></section>
    <section><span>风险概况</span><strong>${level} · ${analysis.summary.riskCount} 人 (${riskRate}%)</strong></section>
    <section><span>当前规则</span><strong>${analysis.rules.passLine}/${analysis.rules.watchLine}/${analysis.rules.excellentLine}</strong></section>
  `;
}

function renderDataCheck(analysis) {
  const root = document.querySelector("#dataCheckGrid");
  if (!root) return;
  const subjectNames = analysis.subjectNames || [];
  const warnings = [];
  if (analysis.summary.studentCount < 5) warnings.push("样本人数较少，统计结论仅适合演示。");
  if (analysis.summary.classCount === 1) warnings.push("当前只有一个班级，班级间对比维度会减少。");
  if (analysis.summary.riskCount / Math.max(analysis.summary.studentCount, 1) > 0.35) warnings.push("风险学生占比较高，建议优先查看预警中心。");
  if (analysis.scoreComponentInfo?.enabled) warnings.push("已识别过程性成绩，系统已按权重合成课程总评。");
  if (!warnings.length) warnings.push("未发现明显异常，数据可以正常用于分析。");
  root.innerHTML = `
    <section><b>识别结果</b><p>${analysis.summary.studentCount} 名学生，${analysis.summary.classCount} 个班级，${analysis.summary.subjectCount} 门课程。</p></section>
    <section><b>课程列表</b><p>${subjectNames.slice(0, 10).join("、")}${subjectNames.length > 10 ? " 等" : ""}</p></section>
    <section><b>数据状态</b><p>${warnings.map((item) => `• ${item}`).join("<br>")}</p></section>
    <section><b>修复建议</b><p>如果上传失败，请检查是否包含“学号、姓名、班级”，成绩是否为 0-100 的数字。</p></section>
  `;
}

function renderDemoGuideHints() {
  const hints = {
    "chart-center": "讲解提示：先切换分析维度，再切换图表类型，突出多角度对比。",
    "risk-center": "讲解提示：风险中心用于快速定位重点学生，标签和跟进状态体现可操作性。",
    "profile-center": "讲解提示：学生画像可以展示个人与同伴、个人与班级均分的差距。",
    "report-center": "讲解提示：报告模板说明结果可以面向教师、答辩或家长复用。",
  };
  Object.entries(hints).forEach(([id, text]) => {
    const panel = document.querySelector(`#${id}`);
    if (!panel || panel.querySelector(".demo-hint")) return;
    const hint = document.createElement("div");
    hint.className = "demo-hint";
    hint.textContent = text;
    panel.appendChild(hint);
  });
}

function renderInsightStrip(analysis) {
  const weakestSubject = analysis.subjectDiagnostics[0];
  const topClass = analysis.classDiagnostics[0];
  const highRisk = analysis.summary.highRiskCount;
  const summary = [
    `总体均分 ${analysis.summary.overallAverage}`,
    `优势班级 ${topClass.className}`,
    `薄弱科目 ${weakestSubject.subject}`,
    highRisk ? `高风险学生 ${highRisk} 人` : "当前没有高风险学生",
  ];
  document.querySelector("#insightStrip").innerHTML = summary
    .map((item) => `<section><span>诊断结论</span><strong>${item}</strong></section>`)
    .join("");
}

function renderInnovationLab(lab) {
  if (!lab) return;
  const score = document.querySelector("#healthScore");
  const level = document.querySelector("#healthLevel");
  const briefing = document.querySelector("#smartBriefing");
  const cards = document.querySelector("#innovationCards");
  const simulation = document.querySelector("#targetSimulation");
  const anomalies = document.querySelector("#anomalyInsights");
  if (!score || !level || !briefing || !cards || !simulation || !anomalies) return;

  score.textContent = lab.healthScore;
  level.textContent = lab.healthLevel;
  score.style.setProperty("--health-angle", `${Math.min(100, Math.max(0, lab.healthScore)) * 3.6}deg`);

  briefing.innerHTML = (lab.briefing || [])
    .map((line, index) => `<p><b>${index + 1}</b>${line}</p>`)
    .join("");

  cards.innerHTML = (lab.cards || [])
    .map(
      (card) => `
        <article class="innovation-card">
          <span>${card.title}</span>
          <strong>${card.value}<small>${card.unit || ""}</small></strong>
          <em>${card.level}</em>
          <p>${card.explain}</p>
        </article>
      `
    )
    .join("");

  simulation.innerHTML = (lab.targetSimulation || [])
    .map(
      (item) => `
        <div class="simulation-row">
          <strong>+${item.boost} 分</strong>
          <span>${item.converted} 人越过关注线</span>
          <em>重点：${item.focusSubject}</em>
          <p>${item.message}</p>
        </div>
      `
    )
    .join("");

  anomalies.innerHTML = (lab.anomalies || [])
    .map(
      (item) => `
        <div class="anomaly-item ${item.level}">
          <span>${item.type}</span>
          <strong>${item.title}</strong>
          <p>${item.detail}</p>
        </div>
      `
    )
    .join("");
}

function renderLearningTiers(tiers = [], intervention = []) {
  const tierRoot = document.querySelector("#learningTiers");
  const planRoot = document.querySelector("#weeklyIntervention");
  if (!tierRoot || !planRoot) return;

  tierRoot.innerHTML = tiers
    .map(
      (tier) => `
        <article class="tier-card ${tier.key}">
          <div class="tier-card-head">
            <div>
              <span>${tier.name}</span>
              <strong>${tier.studentCount} 人</strong>
            </div>
            <em>均分 ${tier.average || "-"}</em>
          </div>
          <p>${tier.description}</p>
          <dl>
            <div><dt>重点课程</dt><dd>${tier.focusSubject}</dd></div>
            <div><dt>分层作业</dt><dd>${tier.homework}</dd></div>
            <div><dt>教师动作</dt><dd>${tier.teacherAction}</dd></div>
          </dl>
          <div class="tier-students">
            ${(tier.students || []).length
              ? tier.students.map((student) => `<span>${student.name}<small>${student.className} · ${student.average}</small></span>`).join("")
              : "<span class=\"empty\">当前没有学生进入这一层</span>"}
          </div>
        </article>
      `
    )
    .join("");

  planRoot.innerHTML = intervention
    .map(
      (item, index) => `
        <article class="weekly-step">
          <b>${index + 1}</b>
          <div>
            <span>${item.day}</span>
            <strong>${item.title}</strong>
            <p>${item.action}</p>
            <em>验收：${item.evidence}</em>
          </div>
        </article>
      `
    )
    .join("");
}

function renderScaleNote(analysis) {
  const scale = analysis.scale;
  const root = document.querySelector("#scaleNote");
  if (!scale) {
    root.innerHTML = "";
    return;
  }
  root.innerHTML = `
    <strong>大数据处理说明</strong>
    <span>本次全量分析 ${scale.studentCount} 人；页面展示排行榜 ${scale.returnedStudents} 条、学生画像 ${scale.returnedProfiles} 条、预警 ${scale.returnedRisks} 条，避免大数据页面卡顿。</span>
  `;
}

function renderComponentNote(info) {
  const root = document.querySelector("#componentNote");
  if (!root || !info) return;
  if (!info.enabled) {
    root.innerHTML = `
      <strong>成绩构成</strong>
      <span>${info.description} 如需大学课程过程性评价，可上传“课程-平时分/作业分/期中考/期末考”格式。</span>
    `;
    return;
  }
  const weights = Object.entries(info.weights).map(([name, weight]) => `${name}${weight}`).join(" · ");
  const subjects = info.subjects.map((item) => item.subject).join("、");
  root.innerHTML = `
    <strong>过程性成绩已启用</strong>
    <span>${info.description} 已识别课程：${subjects}。权重：${weights}。</span>
  `;
}

function renderMetrics(summary) {
  const root = document.querySelector("#metrics");
  const template = document.querySelector("#metricTemplate");
  root.innerHTML = "";
  metrics.forEach(([label, key]) => {
    const node = template.content.firstElementChild.cloneNode(true);
    node.querySelector("span").textContent = t(label);
    node.querySelector("strong").textContent = summary[key];
    root.appendChild(node);
  });
}

function drawBars(canvasId, labels, values, options = {}) {
  const { ctx, width, height } = prepareCanvas(canvasId, { minWidth: 320 });

  const padding = { top: 24, right: 24, bottom: 48, left: 46 };
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;
  const maxValue = Math.max(options.minMax || 1, Math.ceil(Math.max(...values, 1) / 10) * 10);
  const barWidth = Math.min(54, (plotWidth / values.length) * 0.56);
  const gap = plotWidth / values.length;

  ctx.strokeStyle = "#d8e0e8";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(padding.left, padding.top);
  ctx.lineTo(padding.left, padding.top + plotHeight);
  ctx.lineTo(padding.left + plotWidth, padding.top + plotHeight);
  ctx.stroke();

  ctx.fillStyle = "#687586";
  ctx.font = "12px Microsoft YaHei, Arial";
  const tickStep = maxValue <= 10 ? 2 : 20;
  for (let tick = 0; tick <= maxValue; tick += tickStep) {
    const y = padding.top + plotHeight - (tick / maxValue) * plotHeight;
    ctx.fillText(tick, 10, y + 4);
    ctx.strokeStyle = "#edf1f4";
    ctx.beginPath();
    ctx.moveTo(padding.left, y);
    ctx.lineTo(padding.left + plotWidth, y);
    ctx.stroke();
  }

  labels.forEach((label, index) => {
    const value = values[index];
    const x = padding.left + gap * index + (gap - barWidth) / 2;
    const barHeight = (value / maxValue) * plotHeight;
    const y = padding.top + plotHeight - barHeight;
    const gradient = ctx.createLinearGradient(0, y, 0, padding.top + plotHeight);
    gradient.addColorStop(0, options.color || "#3467d6");
    gradient.addColorStop(1, options.tail || "#79b8a8");
    ctx.fillStyle = gradient;
    ctx.fillRect(x, y, barWidth, barHeight);

    ctx.fillStyle = "#17212b";
    ctx.textAlign = "center";
    ctx.fillText(value, x + barWidth / 2, y - 7);
    ctx.fillStyle = "#687586";
    ctx.fillText(label, x + barWidth / 2, height - 18);
  });
}

function getMainChartDataset() {
  const data = window.currentAnalysis.chartData[window.chartView];
  if (!data) {
    window.chartView = "subjectAverage";
    return getMainChartDataset();
  }
  if (window.chartView.startsWith("subject")) {
    return filterDatasetBySubjects(data);
  }
  return { ...data, detail: "" };
}

function filterDatasetBySubjects(data) {
  const labels = [];
  const values = [];
  const indexes = [];
  (data.labels || []).forEach((label, index) => {
    if (window.selectedSubjects.includes(label)) {
      labels.push(label);
      values.push((data.values || [])[index]);
      indexes.push(index);
    }
  });
  const result = { ...data, labels, values, detail: data.detail || `已选择 ${labels.length} 个科目` };
  if (data.series) {
    result.series = data.series.map((item) => ({
      ...item,
      values: indexes.map((index) => item.values[index]),
    }));
  }
  if (data.boxes) {
    result.boxes = indexes.map((index) => data.boxes[index]);
  }
  if (data.points) {
    result.points = data.points.filter((point) => labels.includes(point.label));
  }
  return result;
}

function prepareCanvas(canvasId, options = {}) {
  const canvas = document.querySelector(canvasId);
  const scale = window.devicePixelRatio || 1;
  const minWidth = options.minWidth || (canvas?.id === "mainChart" ? 420 : 260);
  const parent = canvas.parentElement;
  if (parent) parent.scrollLeft = 0;
  const parentWidth = parent ? parent.getBoundingClientRect().width : canvas.getBoundingClientRect().width;
  const style = getComputedStyle(canvas);
  const horizontalPadding = parseFloat(style.paddingLeft || 0) + parseFloat(style.paddingRight || 0);
  const border = parseFloat(style.borderLeftWidth || 0) + parseFloat(style.borderRightWidth || 0);
  const availableWidth = Math.floor(parentWidth - horizontalPadding - border);
  const width = Math.max(Math.min(availableWidth || canvas.clientWidth || 0, 1600), minWidth);
  const height = Number(canvas.getAttribute("height"));
  canvas.style.width = "100%";
  canvas.style.maxWidth = "100%";
  canvas.width = width * scale;
  canvas.height = height * scale;
  const ctx = canvas.getContext("2d");
  ctx.scale(scale, scale);
  ctx.clearRect(0, 0, width, height);
  ctx.font = "13px Microsoft YaHei, Arial";
  return { canvas, ctx, width, height };
}

function renderMainChart() {
  const dataset = getMainChartDataset();
  const type = window.chartType || "column";
  const labels = dataset.labels || [];
  const values = dataset.values || [];
  const positiveValues = values.map((value) => Math.abs(value || 0));
  if (type === "bar") {
    values.some((value) => value < 0) ? drawHorizontalDivergingBars("#mainChart", labels, values) : drawHorizontalBars("#mainChart", labels, values);
  }
  if (type === "column") {
    values.some((value) => value < 0) ? drawDivergingBars("#mainChart", labels, values) : drawBars("#mainChart", labels, values, { color: "#3467d6", tail: "#8eb1ef" });
  }
  if (type === "line") drawLineChart("#mainChart", labels, values);
  if (type === "area") drawAreaChart("#mainChart", labels, values);
  if (type === "pie") drawPieChart("#mainChart", labels, positiveValues);
  if (type === "donut") drawDonutChart("#mainChart", labels, positiveValues);
  if (type === "radar") drawRadarChart("#mainChart", labels, positiveValues);
  if (type === "grouped") drawGroupedBars("#mainChart", dataset);
  if (type === "stacked") drawStackedBars("#mainChart", dataset);
  if (type === "heatmap") drawHeatmap("#mainChart", dataset);
  if (type === "scatter") drawScatterChart("#mainChart", dataset);
  if (type === "bubble") drawBubbleChart("#mainChart", dataset);
  if (type === "gauge") drawGaugeChart("#mainChart", { ...dataset, values: positiveValues });
  if (type === "box") drawBoxPlot("#mainChart", dataset);
  if (type === "waterfall") drawWaterfallChart("#mainChart", labels, values);
  if (type === "lollipop") drawLollipopChart("#mainChart", labels, values);
  renderChartSummary(dataset, type);
  renderChartExplanation(dataset, type);
  syncChartButtons();
}

function drawHorizontalBars(canvasId, labels, values) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const padding = { top: 28, right: 42, bottom: 26, left: 96 };
  const plotWidth = width - padding.left - padding.right;
  const rowHeight = (height - padding.top - padding.bottom) / values.length;
  const maxValue = Math.max(...values, 1);
  labels.forEach((label, index) => {
    const y = padding.top + index * rowHeight + rowHeight * 0.22;
    const barWidth = (values[index] / maxValue) * plotWidth;
    ctx.fillStyle = "#687586";
    ctx.textAlign = "right";
    ctx.fillText(label, padding.left - 10, y + 14);
    ctx.fillStyle = "#dce9f8";
    ctx.fillRect(padding.left, y, plotWidth, rowHeight * 0.5);
    ctx.fillStyle = "#3467d6";
    ctx.fillRect(padding.left, y, barWidth, rowHeight * 0.5);
    ctx.fillStyle = "#17212b";
    ctx.textAlign = "left";
    ctx.fillText(values[index], padding.left + barWidth + 8, y + 14);
  });
}

function drawHorizontalDivergingBars(canvasId, labels, values) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const padding = { top: 28, right: 42, bottom: 26, left: 112 };
  const plotWidth = width - padding.left - padding.right;
  const rowHeight = (height - padding.top - padding.bottom) / Math.max(values.length, 1);
  const maxAbs = Math.max(...values.map((value) => Math.abs(value)), 1);
  const zeroX = padding.left + plotWidth / 2;
  ctx.strokeStyle = "#d8e0e8";
  ctx.beginPath();
  ctx.moveTo(zeroX, padding.top);
  ctx.lineTo(zeroX, height - padding.bottom);
  ctx.stroke();
  labels.forEach((label, index) => {
    const value = values[index] || 0;
    const y = padding.top + index * rowHeight + rowHeight * 0.22;
    const barWidth = (Math.abs(value) / maxAbs) * (plotWidth / 2 - 8);
    const x = value >= 0 ? zeroX : zeroX - barWidth;
    ctx.fillStyle = value >= 0 ? "#21806a" : "#b43b3b";
    ctx.fillRect(x, y, barWidth, rowHeight * 0.5);
    ctx.fillStyle = "#687586";
    ctx.textAlign = "right";
    ctx.fillText(shortLabel(label, 10), padding.left - 10, y + 14);
    ctx.fillStyle = "#17212b";
    ctx.textAlign = value >= 0 ? "left" : "right";
    ctx.fillText(value, value >= 0 ? x + barWidth + 6 : x - 6, y + 14);
  });
}

function drawDivergingBars(canvasId, labels, values) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const padding = chartPadding();
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;
  const maxAbs = Math.max(...values.map((value) => Math.abs(value)), 1);
  const gap = plotWidth / Math.max(values.length, 1);
  const barWidth = Math.min(48, gap * 0.52);
  const zeroY = padding.top + plotHeight / 2;
  drawAxes(ctx, width, height, padding);
  ctx.strokeStyle = "#aeb8c2";
  ctx.beginPath();
  ctx.moveTo(padding.left, zeroY);
  ctx.lineTo(width - padding.right, zeroY);
  ctx.stroke();
  labels.forEach((label, index) => {
    const value = values[index] || 0;
    const barHeight = (Math.abs(value) / maxAbs) * (plotHeight / 2 - 8);
    const x = padding.left + index * gap + (gap - barWidth) / 2;
    const y = value >= 0 ? zeroY - barHeight : zeroY;
    ctx.fillStyle = value >= 0 ? "#21806a" : "#b43b3b";
    ctx.fillRect(x, y, barWidth, Math.max(barHeight, 2));
    ctx.fillStyle = "#687586";
    ctx.textAlign = "center";
    ctx.fillText(shortLabel(label, 6), x + barWidth / 2, height - 18);
  });
}

function drawLineChart(canvasId, labels, values) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const padding = { top: 28, right: 34, bottom: 48, left: 46 };
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;
  const maxValue = Math.max(...values, 1);
  const minValue = Math.min(...values, 0);
  const range = Math.max(maxValue - minValue, 1);
  ctx.strokeStyle = "#d8e0e8";
  ctx.beginPath();
  ctx.moveTo(padding.left, padding.top);
  ctx.lineTo(padding.left, padding.top + plotHeight);
  ctx.lineTo(padding.left + plotWidth, padding.top + plotHeight);
  ctx.stroke();
  const points = values.map((value, index) => {
    const x = padding.left + (plotWidth / Math.max(values.length - 1, 1)) * index;
    const y = padding.top + plotHeight - ((value - minValue) / range) * plotHeight;
    return { x, y, value };
  });
  ctx.strokeStyle = "#21806a";
  ctx.lineWidth = 3;
  ctx.beginPath();
  points.forEach((point, index) => index ? ctx.lineTo(point.x, point.y) : ctx.moveTo(point.x, point.y));
  ctx.stroke();
  points.forEach((point, index) => {
    ctx.fillStyle = "#21806a";
    ctx.beginPath();
    ctx.arc(point.x, point.y, 4, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#687586";
    ctx.textAlign = "center";
    ctx.fillText(labels[index], point.x, height - 18);
  });
}

function drawPieChart(canvasId, labels, values) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const total = values.reduce((sum, value) => sum + value, 0) || 1;
  const colors = ["#21806a", "#3467d6", "#b36b00", "#b43b3b", "#6a5acd", "#607d8b", "#009688"];
  const cx = width * 0.42;
  const cy = height * 0.52;
  const radius = Math.min(width, height) * 0.31;
  let angle = -Math.PI / 2;
  values.forEach((value, index) => {
    const slice = (value / total) * Math.PI * 2;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.arc(cx, cy, radius, angle, angle + slice);
    ctx.closePath();
    ctx.fillStyle = colors[index % colors.length];
    ctx.fill();
    angle += slice;
  });
  labels.forEach((label, index) => {
    const y = 52 + index * 28;
    ctx.fillStyle = colors[index % colors.length];
    ctx.fillRect(width * 0.72, y - 11, 14, 14);
    ctx.fillStyle = "#17212b";
    ctx.fillText(`${label}: ${values[index]}`, width * 0.72 + 22, y);
  });
}

function drawRadarChart(canvasId, labels, values) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const maxValue = Math.max(...values, 100, 1);
  const cx = width / 2;
  const cy = height / 2 + 8;
  const radius = Math.min(width, height) * 0.32;
  const points = labels.map((label, index) => {
    const angle = -Math.PI / 2 + (Math.PI * 2 * index) / labels.length;
    const valueRadius = (values[index] / maxValue) * radius;
    return {
      label,
      x: cx + Math.cos(angle) * valueRadius,
      y: cy + Math.sin(angle) * valueRadius,
      ax: cx + Math.cos(angle) * radius,
      ay: cy + Math.sin(angle) * radius,
    };
  });
  for (let level = 1; level <= 4; level += 1) {
    ctx.beginPath();
    labels.forEach((_, index) => {
      const angle = -Math.PI / 2 + (Math.PI * 2 * index) / labels.length;
      const r = (radius * level) / 4;
      const x = cx + Math.cos(angle) * r;
      const y = cy + Math.sin(angle) * r;
      index ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
    });
    ctx.closePath();
    ctx.strokeStyle = "#d8e0e8";
    ctx.stroke();
  }
  points.forEach((point) => {
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(point.ax, point.ay);
    ctx.strokeStyle = "#edf1f4";
    ctx.stroke();
    ctx.fillStyle = "#687586";
    ctx.textAlign = "center";
    ctx.fillText(point.label, point.ax, point.ay);
  });
  ctx.beginPath();
  points.forEach((point, index) => index ? ctx.lineTo(point.x, point.y) : ctx.moveTo(point.x, point.y));
  ctx.closePath();
  ctx.fillStyle = "rgba(52, 103, 214, 0.22)";
  ctx.strokeStyle = "#3467d6";
  ctx.lineWidth = 2;
  ctx.fill();
  ctx.stroke();
}

function drawAreaChart(canvasId, labels, values) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const points = getLinePoints(width, height, values);
  const padding = chartPadding();
  drawAxes(ctx, width, height, padding);
  const baseY = height - padding.bottom;
  const gradient = ctx.createLinearGradient(0, padding.top, 0, baseY);
  gradient.addColorStop(0, "rgba(52, 103, 214, 0.38)");
  gradient.addColorStop(1, "rgba(52, 103, 214, 0.04)");
  ctx.beginPath();
  points.forEach((point, index) => index ? ctx.lineTo(point.x, point.y) : ctx.moveTo(point.x, point.y));
  ctx.lineTo(points[points.length - 1]?.x || padding.left, baseY);
  ctx.lineTo(points[0]?.x || padding.left, baseY);
  ctx.closePath();
  ctx.fillStyle = gradient;
  ctx.fill();
  ctx.strokeStyle = "#3467d6";
  ctx.lineWidth = 3;
  ctx.beginPath();
  points.forEach((point, index) => index ? ctx.lineTo(point.x, point.y) : ctx.moveTo(point.x, point.y));
  ctx.stroke();
  drawPointLabels(ctx, labels, points, height);
}

function drawDonutChart(canvasId, labels, values) {
  drawPieChart(canvasId, labels, values);
  const { ctx, width, height } = prepareCanvas(canvasId);
  const total = values.reduce((sum, value) => sum + Math.max(value, 0), 0) || 1;
  const cx = width * 0.42;
  const cy = height * 0.52;
  const radius = Math.min(width, height) * 0.31;
  let angle = -Math.PI / 2;
  values.forEach((value, index) => {
    const slice = (Math.max(value, 0) / total) * Math.PI * 2;
    ctx.beginPath();
    ctx.arc(cx, cy, radius, angle, angle + slice);
    ctx.arc(cx, cy, radius * 0.58, angle + slice, angle, true);
    ctx.closePath();
    ctx.fillStyle = chartColors[index % chartColors.length];
    ctx.fill();
    angle += slice;
  });
  ctx.fillStyle = "#fff";
  ctx.beginPath();
  ctx.arc(cx, cy, radius * 0.44, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#102030";
  ctx.font = "700 18px Microsoft YaHei, Arial";
  ctx.textAlign = "center";
  ctx.fillText(total.toFixed(1).replace(".0", ""), cx, cy + 6);
  drawLegend(ctx, labels, values, width);
}

function drawGroupedBars(canvasId, dataset) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const labels = dataset.labels || [];
  const series = normalizeSeries(dataset);
  const padding = chartPadding();
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;
  const maxValue = Math.max(...series.flatMap((item) => item.values), 1);
  const groupWidth = plotWidth / Math.max(labels.length, 1);
  const barWidth = Math.min(20, (groupWidth * 0.74) / Math.max(series.length, 1));
  drawAxes(ctx, width, height, padding);
  labels.forEach((label, labelIndex) => {
    const startX = padding.left + labelIndex * groupWidth + (groupWidth - barWidth * series.length) / 2;
    series.forEach((item, seriesIndex) => {
      const value = item.values[labelIndex] || 0;
      const barHeight = (value / maxValue) * plotHeight;
      const x = startX + seriesIndex * barWidth;
      const y = padding.top + plotHeight - barHeight;
      ctx.fillStyle = chartColors[seriesIndex % chartColors.length];
      ctx.fillRect(x, y, barWidth - 2, barHeight);
    });
    ctx.fillStyle = "#687586";
    ctx.textAlign = "center";
    ctx.fillText(shortLabel(label), padding.left + labelIndex * groupWidth + groupWidth / 2, height - 18);
  });
  drawSeriesLegend(ctx, series, width);
}

function drawStackedBars(canvasId, dataset) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const labels = dataset.labels || [];
  const series = normalizeSeries(dataset);
  const padding = chartPadding();
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;
  const totals = labels.map((_, index) => series.reduce((sum, item) => sum + (item.values[index] || 0), 0));
  const maxValue = Math.max(...totals, 1);
  const gap = plotWidth / Math.max(labels.length, 1);
  const barWidth = Math.min(48, gap * 0.54);
  drawAxes(ctx, width, height, padding);
  labels.forEach((label, labelIndex) => {
    let y = padding.top + plotHeight;
    const x = padding.left + labelIndex * gap + (gap - barWidth) / 2;
    series.forEach((item, seriesIndex) => {
      const value = item.values[labelIndex] || 0;
      const barHeight = (value / maxValue) * plotHeight;
      y -= barHeight;
      ctx.fillStyle = chartColors[seriesIndex % chartColors.length];
      ctx.fillRect(x, y, barWidth, barHeight);
    });
    ctx.fillStyle = "#687586";
    ctx.textAlign = "center";
    ctx.fillText(shortLabel(label), x + barWidth / 2, height - 18);
  });
  drawSeriesLegend(ctx, series, width);
}

function drawHeatmap(canvasId, dataset) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const xLabels = dataset.xLabels || dataset.labels || [];
  const yLabels = dataset.yLabels || [dataset.title || "数据"];
  const matrix = dataset.matrix || [dataset.values || []];
  const padding = { top: 34, right: 24, bottom: 52, left: 96 };
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;
  const cellWidth = plotWidth / Math.max(xLabels.length, 1);
  const cellHeight = plotHeight / Math.max(yLabels.length, 1);
  const allValues = matrix.flat();
  const minValue = Math.min(...allValues, 0);
  const maxValue = Math.max(...allValues, 1);
  yLabels.forEach((rowLabel, rowIndex) => {
    ctx.fillStyle = "#687586";
    ctx.textAlign = "right";
    ctx.fillText(shortLabel(rowLabel, 7), padding.left - 10, padding.top + rowIndex * cellHeight + cellHeight / 2 + 4);
    xLabels.forEach((colLabel, colIndex) => {
      const value = matrix[rowIndex]?.[colIndex] || 0;
      const ratio = (value - minValue) / Math.max(maxValue - minValue, 1);
      const x = padding.left + colIndex * cellWidth;
      const y = padding.top + rowIndex * cellHeight;
      ctx.fillStyle = heatColor(ratio);
      ctx.fillRect(x + 1, y + 1, cellWidth - 2, cellHeight - 2);
      if (cellWidth > 42 && cellHeight > 22) {
        ctx.fillStyle = ratio > 0.58 ? "#fff" : "#17212b";
        ctx.textAlign = "center";
        ctx.fillText(value, x + cellWidth / 2, y + cellHeight / 2 + 4);
      }
    });
  });
  xLabels.forEach((label, index) => {
    ctx.fillStyle = "#687586";
    ctx.textAlign = "center";
    ctx.fillText(shortLabel(label, 6), padding.left + index * cellWidth + cellWidth / 2, height - 22);
  });
}

function drawScatterChart(canvasId, dataset) {
  drawPointChart(canvasId, normalizePoints(dataset), false);
}

function drawBubbleChart(canvasId, dataset) {
  drawPointChart(canvasId, normalizePoints(dataset), true);
}

function drawPointChart(canvasId, points, bubble) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const padding = chartPadding();
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;
  const xValues = points.map((point) => point.x);
  const yValues = points.map((point) => point.y);
  const minX = Math.min(...xValues, 0);
  const maxX = Math.max(...xValues, 1);
  const minY = Math.min(...yValues, 0);
  const maxY = Math.max(...yValues, 1);
  drawAxes(ctx, width, height, padding);
  points.forEach((point, index) => {
    const x = padding.left + ((point.x - minX) / Math.max(maxX - minX, 1)) * plotWidth;
    const y = padding.top + plotHeight - ((point.y - minY) / Math.max(maxY - minY, 1)) * plotHeight;
    const radius = bubble ? Math.min(28, Math.max(6, point.r || 8)) : 6;
    ctx.fillStyle = bubble ? "rgba(52, 103, 214, 0.34)" : chartColors[index % chartColors.length];
    ctx.strokeStyle = chartColors[index % chartColors.length];
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = "#17212b";
    ctx.textAlign = "center";
    ctx.fillText(shortLabel(point.label, 6), x, y - radius - 6);
  });
}

function drawGaugeChart(canvasId, dataset) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const value = Math.max(0, Math.min(100, (dataset.values || [0])[0] || 0));
  const cx = width / 2;
  const cy = height * 0.72;
  const radius = Math.min(width, height) * 0.34;
  const start = Math.PI;
  const end = Math.PI * 2;
  ctx.lineWidth = 24;
  ctx.strokeStyle = "#d8e0e8";
  ctx.beginPath();
  ctx.arc(cx, cy, radius, start, end);
  ctx.stroke();
  ctx.strokeStyle = value >= 85 ? "#21806a" : value >= 70 ? "#3467d6" : value >= 60 ? "#b36b00" : "#b43b3b";
  ctx.beginPath();
  ctx.arc(cx, cy, radius, start, start + (value / 100) * Math.PI);
  ctx.stroke();
  const angle = start + (value / 100) * Math.PI;
  ctx.strokeStyle = "#17212b";
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(cx, cy);
  ctx.lineTo(cx + Math.cos(angle) * (radius - 18), cy + Math.sin(angle) * (radius - 18));
  ctx.stroke();
  ctx.fillStyle = "#102030";
  ctx.font = "700 34px Microsoft YaHei, Arial";
  ctx.textAlign = "center";
  ctx.fillText(value.toFixed(1).replace(".0", ""), cx, cy - 18);
  ctx.font = "13px Microsoft YaHei, Arial";
  ctx.fillStyle = "#687586";
  ctx.fillText(dataset.labels?.[0] || dataset.title || "指标", cx, cy + 18);
  ["0", "60", "75", "85", "100"].forEach((label) => {
    const markAngle = start + (Number(label) / 100) * Math.PI;
    ctx.fillText(label, cx + Math.cos(markAngle) * (radius + 28), cy + Math.sin(markAngle) * (radius + 28));
  });
}

function drawBoxPlot(canvasId, dataset) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const boxes = normalizeBoxes(dataset);
  const padding = chartPadding();
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;
  const minValue = Math.min(...boxes.map((box) => box.min), 0);
  const maxValue = Math.max(...boxes.map((box) => box.max), 100);
  const gap = plotWidth / Math.max(boxes.length, 1);
  drawAxes(ctx, width, height, padding);
  const yOf = (value) => padding.top + plotHeight - ((value - minValue) / Math.max(maxValue - minValue, 1)) * plotHeight;
  boxes.forEach((box, index) => {
    const cx = padding.left + index * gap + gap / 2;
    const boxWidth = Math.min(42, gap * 0.45);
    ctx.strokeStyle = "#3467d6";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(cx, yOf(box.min));
    ctx.lineTo(cx, yOf(box.max));
    ctx.stroke();
    ctx.fillStyle = "rgba(52, 103, 214, 0.16)";
    ctx.strokeStyle = "#3467d6";
    ctx.fillRect(cx - boxWidth / 2, yOf(box.q3), boxWidth, yOf(box.q1) - yOf(box.q3));
    ctx.strokeRect(cx - boxWidth / 2, yOf(box.q3), boxWidth, yOf(box.q1) - yOf(box.q3));
    ctx.strokeStyle = "#b43b3b";
    ctx.beginPath();
    ctx.moveTo(cx - boxWidth / 2, yOf(box.median));
    ctx.lineTo(cx + boxWidth / 2, yOf(box.median));
    ctx.stroke();
    ctx.fillStyle = "#687586";
    ctx.textAlign = "center";
    ctx.fillText(shortLabel(box.label, 6), cx, height - 18);
  });
}

function drawWaterfallChart(canvasId, labels, values) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const padding = chartPadding();
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;
  const base = values[0] || 0;
  const deltas = values.map((value, index) => index === 0 ? value : value - values[index - 1]);
  let running = 0;
  const totals = deltas.map((delta) => {
    const start = running;
    running += delta;
    return { start, end: running, delta };
  });
  const minValue = Math.min(0, ...totals.map((item) => Math.min(item.start, item.end)));
  const maxValue = Math.max(base, ...totals.map((item) => Math.max(item.start, item.end)), 1);
  const yOf = (value) => padding.top + plotHeight - ((value - minValue) / Math.max(maxValue - minValue, 1)) * plotHeight;
  const gap = plotWidth / Math.max(values.length, 1);
  const barWidth = Math.min(42, gap * 0.52);
  drawAxes(ctx, width, height, padding);
  totals.forEach((item, index) => {
    const x = padding.left + index * gap + (gap - barWidth) / 2;
    const y = yOf(Math.max(item.start, item.end));
    const barHeight = Math.abs(yOf(item.start) - yOf(item.end));
    ctx.fillStyle = item.delta >= 0 ? "#21806a" : "#b43b3b";
    ctx.fillRect(x, y, barWidth, Math.max(barHeight, 2));
    ctx.fillStyle = "#687586";
    ctx.textAlign = "center";
    ctx.fillText(shortLabel(labels[index], 6), x + barWidth / 2, height - 18);
  });
}

function drawLollipopChart(canvasId, labels, values) {
  const { ctx, width, height } = prepareCanvas(canvasId);
  const padding = chartPadding();
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;
  const maxValue = Math.max(...values, 1);
  const gap = plotWidth / Math.max(values.length, 1);
  drawAxes(ctx, width, height, padding);
  labels.forEach((label, index) => {
    const x = padding.left + index * gap + gap / 2;
    const y = padding.top + plotHeight - ((values[index] || 0) / maxValue) * plotHeight;
    ctx.strokeStyle = "#8eb1ef";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(x, padding.top + plotHeight);
    ctx.lineTo(x, y);
    ctx.stroke();
    ctx.fillStyle = "#3467d6";
    ctx.beginPath();
    ctx.arc(x, y, 8, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#687586";
    ctx.textAlign = "center";
    ctx.fillText(shortLabel(label, 6), x, height - 18);
  });
}

function chartPadding() {
  return { top: 30, right: 34, bottom: 48, left: 54 };
}

function drawAxes(ctx, width, height, padding) {
  ctx.strokeStyle = "#d8e0e8";
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(padding.left, padding.top);
  ctx.lineTo(padding.left, height - padding.bottom);
  ctx.lineTo(width - padding.right, height - padding.bottom);
  ctx.stroke();
}

function getLinePoints(width, height, values) {
  const padding = chartPadding();
  const plotWidth = width - padding.left - padding.right;
  const plotHeight = height - padding.top - padding.bottom;
  const maxValue = Math.max(...values, 1);
  const minValue = Math.min(...values, 0);
  const range = Math.max(maxValue - minValue, 1);
  return values.map((value, index) => ({
    x: padding.left + (plotWidth / Math.max(values.length - 1, 1)) * index,
    y: padding.top + plotHeight - ((value - minValue) / range) * plotHeight,
    value,
  }));
}

function drawPointLabels(ctx, labels, points, height) {
  points.forEach((point, index) => {
    ctx.fillStyle = "#3467d6";
    ctx.beginPath();
    ctx.arc(point.x, point.y, 4, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#687586";
    ctx.textAlign = "center";
    ctx.fillText(shortLabel(labels[index], 6), point.x, height - 18);
  });
}

function normalizeSeries(dataset) {
  if (dataset.series && dataset.series.length) return dataset.series;
  return [{ name: dataset.title || "数据", values: dataset.values || [] }];
}

function normalizePoints(dataset) {
  if (dataset.points && dataset.points.length) return dataset.points;
  const values = dataset.values || [];
  return (dataset.labels || []).map((label, index) => ({
    label,
    x: index + 1,
    y: values[index] || 0,
    r: Math.max(6, (values[index] || 0) / 8),
    value: values[index] || 0,
  }));
}

function normalizeBoxes(dataset) {
  if (dataset.boxes && dataset.boxes.length) return dataset.boxes;
  return (dataset.labels || []).map((label, index) => {
    const value = (dataset.values || [])[index] || 0;
    return {
      label,
      min: Math.max(0, value - 8),
      q1: Math.max(0, value - 3),
      median: value,
      q3: Math.min(100, value + 3),
      max: Math.min(100, value + 8),
    };
  });
}

function drawLegend(ctx, labels, values, width) {
  labels.forEach((label, index) => {
    const y = 52 + index * 28;
    ctx.fillStyle = chartColors[index % chartColors.length];
    ctx.fillRect(width * 0.72, y - 11, 14, 14);
    ctx.fillStyle = "#17212b";
    ctx.textAlign = "left";
    ctx.fillText(`${shortLabel(label, 10)}: ${values[index]}`, width * 0.72 + 22, y);
  });
}

function drawSeriesLegend(ctx, series, width) {
  series.forEach((item, index) => {
    const x = width - 160;
    const y = 28 + index * 22;
    ctx.fillStyle = chartColors[index % chartColors.length];
    ctx.fillRect(x, y - 10, 12, 12);
    ctx.fillStyle = "#40505f";
    ctx.textAlign = "left";
    ctx.fillText(item.name, x + 18, y);
  });
}

function heatColor(ratio) {
  const r = Math.round(230 - ratio * 170);
  const g = Math.round(242 - ratio * 95);
  const b = Math.round(248 - ratio * 130);
  return `rgb(${r}, ${g}, ${b})`;
}

function shortLabel(label, length = 8) {
  const text = String(label || "");
  return text.length > length ? `${text.slice(0, length)}…` : text;
}

function renderChartSummary(dataset, type) {
  const values = dataset.values || [];
  const labels = dataset.labels || [];
  const max = values.length ? Math.max(...values) : 0;
  const min = values.length ? Math.min(...values) : 0;
  const maxIndex = values.indexOf(max);
  const minIndex = values.indexOf(min);
  const shapeNote = dataset.series ? `包含 ${dataset.series.length} 组对比序列。` : dataset.matrix ? "当前维度支持矩阵热力分析。" : dataset.points ? "当前维度支持散点/气泡对比。" : dataset.boxes ? "当前维度支持箱线分布。" : "";
  document.querySelector("#chartSummary").innerHTML = `
    <h3>${t(dataset.title)}</h3>
    <p>当前图表：${chartTypeName(type)}。${dataset.detail || ""}</p>
    <p>${shapeNote}</p>
    <p>最高：${labels[maxIndex] || "-"} ${max}</p>
    <p>最低：${labels[minIndex] || "-"} ${min}</p>
    <p>可切换图表类型和分析维度，用于路演时展示均分、结构、分布、风险、差距等不同角度。</p>
  `;
}

function renderChartExplanation(dataset, type) {
  const root = document.querySelector("#chartExplain");
  if (!root) return;
  const values = dataset.values || [];
  const labels = dataset.labels || [];
  if (!values.length) {
    root.innerHTML = "<strong>图表解读</strong><p>当前维度暂无可解读数据。</p>";
    return;
  }
  const max = Math.max(...values);
  const min = Math.min(...values);
  const maxLabel = labels[values.indexOf(max)] || "最高项";
  const minLabel = labels[values.indexOf(min)] || "最低项";
  const spread = Number((max - min).toFixed(1));
  const advice = buildChartAdvice(dataset, maxLabel, minLabel, spread);
  root.innerHTML = `
    <strong>图表解读 · 推荐 ${chartTypeName(recommendChartType(window.chartView))}</strong>
    <p>${dataset.title} 中，${maxLabel} 最高（${max}），${minLabel} 最低（${min}），差距 ${spread}。</p>
    <p>${advice}</p>
  `;
}

function buildChartAdvice(dataset, maxLabel, minLabel, spread) {
  const title = dataset.title || "";
  if (title.includes("风险")) return `${maxLabel} 风险数量更突出，建议优先查看预警中心并安排跟进。`;
  if (title.includes("及格") || title.includes("优秀") || title.includes("质量")) return `${minLabel} 是当前质量短板，适合安排分层练习和基础题讲评。`;
  if (title.includes("热力")) return "颜色较浅的班级-科目组合就是短板位置，路演时可以重点讲这个定位能力。";
  if (title.includes("箱线")) return "箱线图可以说明成绩离散程度，箱体越长代表学生差异越明显。";
  if (spread >= 20) return `${maxLabel} 与 ${minLabel} 差距较大，说明需要做针对性教学调整。`;
  return "整体差异不算特别大，可以把重点放在稳定提升和个别学生跟踪。";
}

function recommendChartType(view) {
  if (view === "classSubjectHeatmap") return "heatmap";
  if (view === "riskPie") return "donut";
  if (view === "classRisk") return "stacked";
  if (view === "subjectQuality" || view === "classQuality") return "grouped";
  if (view === "subjectBox") return "box";
  if (view === "classScatter") return "bubble";
  if (view === "subjectScatter") return "scatter";
  if (view === "overallGauge") return "gauge";
  if (view === "subjectGapFromAverage") return "bar";
  return "column";
}

function chartTypeName(type) {
  return {
    column: "柱状图",
    bar: "条形图",
    line: "折线图",
    area: "面积图",
    pie: "饼图",
    donut: "环形图",
    radar: "雷达图",
    grouped: "分组柱状图",
    stacked: "堆叠柱状图",
    heatmap: "热力图",
    scatter: "散点图",
    bubble: "气泡图",
    gauge: "仪表盘",
    box: "箱线图",
    waterfall: "瀑布图",
    lollipop: "棒棒糖图",
  }[type] || type;
}

function syncChartButtons() {
  document.querySelectorAll("[data-chart-type]").forEach((button) => {
    button.classList.toggle("active", button.dataset.chartType === window.chartType);
  });
  document.querySelectorAll("[data-chart-view]").forEach((button) => {
    button.classList.toggle("active", button.dataset.chartView === window.chartView);
  });
}

function renderSubjectChart(subjects) {
  const visible = subjects.filter((item) => window.selectedSubjects.includes(item.subject));
  drawBars(
    "#subjectChart",
    visible.map((item) => item.subject),
    visible.map((item) => item.average),
    { color: "#21806a", tail: "#86c7b8", minMax: 100 }
  );
}

function renderClassChart(classes) {
  drawBars(
    "#classChart",
    classes.map((item) => item.className),
    classes.map((item) => item.average),
    { color: "#3467d6", tail: "#8eb1ef", minMax: 100 }
  );
}

function renderDistributionChart(distribution) {
  drawBars(
    "#distributionChart",
    distribution.map((item) => item.range),
    distribution.map((item) => item.count),
    { color: "#b36b00", tail: "#f2c36b" }
  );
}

function renderTeacherActions(actions) {
  document.querySelector("#teacherActions").innerHTML = actions.length
    ? actions.map((action, index) => `<section><strong>${index + 1}</strong><p>${action}</p></section>`).join("")
    : '<div class="empty">历史快照未保存教师行动建议明细。</div>';
}

function renderClassDiagnostics(items) {
  document.querySelector("#classDiagnostics").innerHTML = items
    .map(
      (item) => `
        <section class="diagnostic-card">
          <div class="card-head">
            <strong>#${item.rank} ${item.className}</strong>
            <span>${item.average} 分</span>
          </div>
          <dl>
            <div><dt>人数</dt><dd>${item.studentCount}</dd></div>
            <div><dt>全科及格率</dt><dd>${item.passRate}%</dd></div>
            <div><dt>班级第一</dt><dd>${item.topStudent}</dd></div>
            <div><dt>风险人数</dt><dd>${item.riskCount}</dd></div>
            <div><dt>短板科目</dt><dd>${item.weakSubject} ${item.weakAverage}</dd></div>
            <div><dt>优势科目</dt><dd>${item.strongSubject} ${item.strongAverage}</dd></div>
          </dl>
          <p>${item.advice}</p>
        </section>
      `
    )
    .join("");
}

function renderSubjectDiagnostics(items) {
  const visible = items.filter((item) => window.selectedSubjects.includes(item.subject));
  document.querySelector("#subjectDiagnostics").innerHTML = visible
    .map(
      (item) => `
        <section class="subject-card">
          <div class="card-head">
            <strong>${item.subject}</strong>
            <span>均分 ${item.average}</span>
          </div>
          <div class="subject-stats">
            <span>及格率 ${item.passRate}%</span>
            <span>优秀率 ${item.excellentRate}%</span>
            <span>最高 ${item.max}</span>
            <span>最低 ${item.min}</span>
          </div>
          <p>${item.advice}</p>
          <div class="mini-columns">
            <div><b>薄弱学生</b>${renderNameChips(item.weakStudents)}</div>
            <div><b>优秀样本</b>${renderNameChips(item.excellentStudents)}</div>
          </div>
        </section>
      `
    )
    .join("");
}

function renderNameChips(items) {
  if (!items.length) return "<span class=\"muted-chip\">暂无</span>";
  return items.map((item) => `<span>${item.name} ${item.score}</span>`).join("");
}

function renderHonorRoll(items) {
  document.querySelector("#honorRoll").innerHTML = items.length
    ? items.map(
        (item) => `
        <section>
          <strong>${item.rank}</strong>
          <div>
            <b>${item.name}</b>
            <p>${item.className} · 总分 ${item.total} · 优势 ${item.bestSubject} ${item.bestScore}</p>
          </div>
        </section>
      `
      )
      .join("")
    : '<div class="empty">历史快照未保存优秀学生明细。</div>';
}

function renderImprovementTargets(items) {
  document.querySelector("#improvementTargets").innerHTML = items.length
    ? items
        .map(
          (item) => `
            <section>
              <strong>${t(riskText[item.riskLevel])}</strong>
              <div>
                <b>${item.name}</b>
                <p>${item.className} · ${item.focusSubject} ${item.focusScore} → 目标 ${item.nextGoal}</p>
              </div>
            </section>
          `
        )
        .join("")
    : '<div class="empty">当前没有需要优先帮扶的学生。</div>';
}

function renderProfileSelector(profiles) {
  const select = document.querySelector("#studentSelect");
  const compareSelect = document.querySelector("#studentCompareSelect");
  if (!profiles.length) {
    select.innerHTML = '<option>暂无学生明细</option>';
    if (compareSelect) compareSelect.innerHTML = '<option>暂无学生明细</option>';
    document.querySelector("#studentProfile").innerHTML = '<div class="empty">历史快照只保存汇总信息，如需学生画像请重新分析原始数据。</div>';
    document.querySelector("#studentCompare").innerHTML = "";
    return;
  }
  const previous = select.value;
  select.innerHTML = profiles
    .map((profile) => `<option value="${profile.studentId}">${profile.rank}. ${profile.name}</option>`)
    .join("");
  if (compareSelect) {
    const previousCompare = compareSelect.value;
    compareSelect.innerHTML = profiles
      .map((profile) => `<option value="${profile.studentId}">${profile.rank}. ${profile.name}</option>`)
      .join("");
    if (previousCompare && profiles.some((item) => item.studentId === previousCompare)) compareSelect.value = previousCompare;
    if (compareSelect.value === select.value && profiles[1]) compareSelect.value = profiles[1].studentId;
    compareSelect.onchange = () => renderStudentCompare(profiles);
  }
  if (previous && profiles.some((item) => item.studentId === previous)) {
    select.value = previous;
  }
  select.onchange = () => {
    renderStudentProfile(profiles.find((item) => item.studentId === select.value));
    renderStudentCompare(profiles);
  };
  renderStudentProfile(profiles.find((item) => item.studentId === select.value) || profiles[0]);
  renderStudentCompare(profiles);
}

function renderStudentProfile(profile) {
  const root = document.querySelector("#studentProfile");
  const weak = profile.weakSubjects.length
    ? profile.weakSubjects.map((item) => `${item.subject} ${item.score}`).join("、")
    : "暂无明显短板";
  const strong = profile.strongSubjects.length
    ? profile.strongSubjects.map((item) => `${item.subject} ${item.score}`).join("、")
    : "继续观察";
  const abilityBars = profile.scores
    .filter((item) => window.selectedSubjects.includes(item.subject))
    .map(
      (item) => `
        <div class="ability-row">
          <span>${item.subject}</span>
          <div><i style="width:${item.score}%"></i><em style="left:${item.classAverage}%"></em></div>
          <b>${item.score}</b>
        </div>
      `
    )
    .join("");

  root.innerHTML = `
    <div class="profile-summary">
      <div>
        <strong>${profile.name}</strong>
        <span>${profile.className} · 第 ${profile.rank} 名 · ${t(riskText[profile.riskLevel])}</span>
      </div>
      <div class="tag-list">${profile.tags.map((tag) => `<span>${tag}</span>`).join("")}</div>
    </div>
    <div class="profile-grid">
      <section>
        <h3>个人概况</h3>
        <p>总分 ${profile.total}，均分 ${profile.average}，科目差距 ${profile.imbalance} 分。</p>
        <p>优势：${strong}</p>
        <p>薄弱：${weak}</p>
      </section>
      <section>
        <h3>能力条对比</h3>
        <p class="hint">彩色条为个人成绩，竖线为所在班级均分。</p>
        ${abilityBars}
      </section>
      <section>
        <h3>双视角建议</h3>
        <p><b>给学生：</b>${profile.studyPlan[0]}</p>
        <p><b>给老师：</b>${profile.studyPlan[1]}</p>
        <p><b>跟踪：</b>${profile.studyPlan[2]}</p>
        <p><b>下一阶段目标：</b>${buildProfileGoal(profile)}</p>
      </section>
    </div>
  `;
}

function buildProfileGoal(profile) {
  const weakest = profile.weakSubjects[0] || profile.scores.slice().sort((a, b) => a.score - b.score)[0];
  if (!weakest) return "保持当前节奏，继续巩固优势科目。";
  return `${weakest.subject} 从 ${weakest.score} 提升到 ${Math.min(100, Math.round(weakest.score + 8))}，先补基础题和高频错题。`;
}

function renderStudentCompare(profiles) {
  const root = document.querySelector("#studentCompare");
  const a = profiles.find((item) => item.studentId === document.querySelector("#studentSelect")?.value);
  const b = profiles.find((item) => item.studentId === document.querySelector("#studentCompareSelect")?.value);
  if (!root || !a || !b || a.studentId === b.studentId) {
    if (root) root.innerHTML = "";
    return;
  }
  const subjectRows = window.selectedSubjects.map((subject) => {
    const aScore = a.scores.find((item) => item.subject === subject)?.score ?? "-";
    const bScore = b.scores.find((item) => item.subject === subject)?.score ?? "-";
    const delta = typeof aScore === "number" && typeof bScore === "number" ? (aScore - bScore).toFixed(1).replace(".0", "") : "-";
    return `<tr><td>${subject}</td><td>${aScore}</td><td>${bScore}</td><td>${delta}</td></tr>`;
  }).join("");
  root.innerHTML = `
    <h3>学生对比</h3>
    <div class="compare-mini-grid">
      <section><span>${a.name}</span><strong>${a.average}</strong><p>第 ${a.rank} 名 · ${t(riskText[a.riskLevel])}</p></section>
      <section><span>${b.name}</span><strong>${b.average}</strong><p>第 ${b.rank} 名 · ${t(riskText[b.riskLevel])}</p></section>
      <section><span>均分差</span><strong>${(a.average - b.average).toFixed(1)}</strong><p>正数表示左侧学生更高。</p></section>
    </div>
    <div class="table-wrap compact-table"><table><thead><tr><th>科目</th><th>${a.name}</th><th>${b.name}</th><th>差值</th></tr></thead><tbody>${subjectRows}</tbody></table></div>
  `;
}

function renderRiskFilters(analysis) {
  const riskFilter = document.querySelector("#riskFilter");
  const classFilter = document.querySelector("#classFilter");
  if (!riskFilter.dataset.ready) {
    riskFilter.innerHTML = `
      <option value="all">全部风险</option>
      <option value="high">只看高风险</option>
      <option value="medium">只看中风险</option>
    `;
    riskFilter.dataset.ready = "1";
    riskFilter.onchange = () => renderRisks(window.currentAnalysis.risks);
  }
  const previousClass = classFilter.value || "all";
  classFilter.innerHTML = '<option value="all">全部班级</option>' +
    analysis.classes.map((item) => `<option value="${item.className}">${item.className}</option>`).join("");
  classFilter.value = [...classFilter.options].some((option) => option.value === previousClass) ? previousClass : "all";
  classFilter.onchange = () => renderRisks(window.currentAnalysis.risks);
}

function renderRisks(risks) {
  const riskValue = document.querySelector("#riskFilter")?.value || "all";
  const classValue = document.querySelector("#classFilter")?.value || "all";
  const filtered = risks.filter((risk) => {
    const riskMatch = riskValue === "all" || risk.riskLevel === riskValue;
    const classMatch = classValue === "all" || risk.className === classValue;
    return riskMatch && classMatch;
  });
  const root = document.querySelector("#riskList");
  if (!filtered.length) {
    root.innerHTML = '<div class="empty">当前筛选条件下没有预警学生。</div>';
    return;
  }
  root.innerHTML = filtered
    .map(
      (risk) => `
      <section class="risk-card ${risk.riskLevel}">
        <strong>${risk.name} · ${risk.className} · ${t(riskText[risk.riskLevel])}</strong>
        <div class="tag-list">${buildRiskTags(risk).map((tag) => `<span>${tag}</span>`).join("")}</div>
        <p>均分 ${risk.average}，风险原因：${risk.weakSubjects}</p>
        <p>${risk.suggestion}</p>
        <p><b>跟进方式：</b>${risk.riskLevel === "high" ? "一对一约谈 + 每周错题跟踪" : "小组帮扶 + 两周观察"}</p>
        <label class="follow-status">跟进状态
          <select>
            <option>未跟进</option>
            <option>已约谈</option>
            <option>已布置练习</option>
            <option>观察中</option>
          </select>
        </label>
      </section>
    `
    )
    .join("");
}

function buildRiskTags(risk) {
  const tags = [];
  if (risk.average < window.currentAnalysis.rules.highRiskAverage) tags.push("均分偏低");
  if (risk.weakSubjects && risk.weakSubjects !== "整体偏低") tags.push("薄弱科目");
  if (risk.riskLevel === "high") tags.push("高优先级");
  if (!tags.length) tags.push("持续观察");
  return tags;
}

function renderStudents(students) {
  const tbody = document.querySelector("#studentRows");
  if (!students.length) {
    tbody.innerHTML = `<tr><td colspan="${window.selectedSubjects.length + 5}">历史快照未保存学生明细，如需排行榜请重新分析原始数据。</td></tr>`;
    return;
  }
  const keyword = (document.querySelector("#studentSearch")?.value || "").trim().toLowerCase();
  const visibleStudents = keyword
    ? students.filter((student) =>
        [student.studentId, student.name, student.className].join(" ").toLowerCase().includes(keyword)
      )
    : students;
  tbody.innerHTML = visibleStudents
    .map((student) => {
      const scoreCells = window.selectedSubjects.map((subject) => `<td>${student.scores[subject]}</td>`).join("");
      return `
        <tr>
          <td><span class="rank">${student.rank}</span></td>
          <td>${student.name}</td>
          <td>${student.className}</td>
          ${scoreCells}
          <td>${student.total}</td>
          <td>${student.average}</td>
        </tr>
      `;
    })
    .join("");
}

function renderStudentTableHeader() {
  const row = document.querySelector("#studentHeaderRow");
  row.innerHTML = `
    <th>排名</th>
    <th>姓名</th>
    <th>班级</th>
    ${window.selectedSubjects.map((subject) => `<th>${subject}</th>`).join("")}
    <th>总分</th>
    <th>均分</th>
  `;
}

function renderSubjectPicker() {
  const root = document.querySelector("#subjectPicker");
  if (!root) return;
  root.innerHTML = window.subjects
    .map(
      (subject) => `
        <label>
          <input type="checkbox" value="${subject}" ${window.selectedSubjects.includes(subject) ? "checked" : ""}>
          ${subject}
        </label>
      `
    )
    .join("");
  root.querySelectorAll("input").forEach((input) => {
    input.addEventListener("change", () => {
      const selected = [...root.querySelectorAll("input:checked")].map((item) => item.value);
      if (!selected.length) {
        input.checked = true;
        showToast("至少保留一个科目");
        return;
      }
      window.selectedSubjects = selected;
      renderAll(window.currentAnalysis);
    });
  });
}

function renderChartViewPicker() {
  const root = document.querySelector("#chartViewPicker");
  if (!root) return;
  root.innerHTML = Object.entries(chartViewNames)
    .map(([key, name]) => `<button data-chart-view="${key}">${t(name)}</button>`)
    .join("");
  root.querySelectorAll("[data-chart-view]").forEach((button) => {
    button.addEventListener("click", () => {
      window.chartView = button.dataset.chartView;
      renderMainChart();
    });
  });
}

function renderExportOptions() {
  const root = document.querySelector("#exportOptions");
  if (!root || root.dataset.ready) return;
  const options = [
    ["summary", "概况"],
    ["subjects", "科目"],
    ["classes", "班级"],
    ["risks", "预警"],
    ["students", "学生表"],
    ["report", "报告"],
  ];
  root.innerHTML = options
    .map(([key, name]) => `<label><input type="checkbox" value="${key}" checked> ${name}</label>`)
    .join("");
  root.dataset.ready = "1";
}

function getAnalysisRules() {
  return {
    passLine: Number(document.querySelector("#rulePassLine").value),
    watchLine: Number(document.querySelector("#ruleWatchLine").value),
    excellentLine: Number(document.querySelector("#ruleExcellentLine").value),
    highRiskAverage: Number(document.querySelector("#ruleHighRiskAverage").value),
    imbalanceLine: Number(document.querySelector("#ruleImbalanceLine").value),
  };
}

function assertValidRules() {
  const rules = getAnalysisRules();
  if (Object.values(rules).some((value) => Number.isNaN(value))) {
    alert("分析规则必须填写数字");
    return false;
  }
  if (!(rules.passLine <= rules.watchLine && rules.watchLine <= rules.excellentLine)) {
    alert("规则需满足：及格线 ≤ 关注线 ≤ 优秀线");
    return false;
  }
  return true;
}

function appendRulesToQuery(query) {
  const rules = getAnalysisRules();
  Object.entries(rules).forEach(([key, value]) => query.set(key, value));
  return query;
}

function setRulePreset(name) {
  const preset = rulePresets[name] || rulePresets.default;
  document.querySelector("#rulePassLine").value = preset.passLine;
  document.querySelector("#ruleWatchLine").value = preset.watchLine;
  document.querySelector("#ruleExcellentLine").value = preset.excellentLine;
  document.querySelector("#ruleHighRiskAverage").value = preset.highRiskAverage;
  document.querySelector("#ruleImbalanceLine").value = preset.imbalanceLine;
}

function loadUiSettings() {
  try {
    return { ...defaultUiSettings, ...JSON.parse(localStorage.getItem("eduInsightUiSettings") || "{}") };
  } catch {
    return { ...defaultUiSettings };
  }
}

function saveUiSettings() {
  localStorage.setItem("eduInsightUiSettings", JSON.stringify(window.uiSettings));
}

function applyUiSettings(settings) {
  const root = document.documentElement;
  root.style.setProperty("--teal-dark", settings.headerColor);
  root.style.setProperty("--blue", settings.blueColor);
  root.style.setProperty("--green", settings.greenColor);
  root.style.setProperty("--bg", settings.bgColor);
  root.style.setProperty("--page-width", settings.width);
  root.style.setProperty("--card-radius", `${settings.radius}px`);
  root.style.setProperty("--chart-height", `${settings.chartHeight}px`);
  document.body.classList.toggle("ui-compact", settings.density === "compact");
  document.body.classList.toggle("ui-comfortable", settings.density === "comfortable");

  document.querySelectorAll("canvas").forEach((canvas) => {
    if (canvas.id === "mainChart") {
      canvas.setAttribute("height", settings.chartHeight);
    } else {
      canvas.setAttribute("height", Math.max(220, settings.chartHeight - 100));
    }
  });
  Object.keys(uiModuleNames).forEach((key) => {
    document.querySelectorAll(`[data-ui-section="${key}"]`).forEach((section) => {
      section.dataset.uiHidden = settings.hiddenModules.includes(key) ? "true" : "false";
    });
  });
  syncUiControls(settings);
}

function syncUiControls(settings) {
  const controls = {
    uiLanguage: settings.language,
    uiHeaderColor: settings.headerColor,
    uiBlueColor: settings.blueColor,
    uiGreenColor: settings.greenColor,
    uiBgColor: settings.bgColor,
    uiWidth: settings.width,
    uiDensity: settings.density,
    uiRadius: settings.radius,
    uiChartHeight: settings.chartHeight,
  };
  Object.entries(controls).forEach(([id, value]) => {
    const input = document.querySelector(`#${id}`);
    if (input && input.value !== String(value)) input.value = value;
  });
  renderUiModuleToggles();
}

function readUiSettingsFromControls() {
  return {
    ...window.uiSettings,
    language: document.querySelector("#uiLanguage").value,
    headerColor: document.querySelector("#uiHeaderColor").value,
    blueColor: document.querySelector("#uiBlueColor").value,
    greenColor: document.querySelector("#uiGreenColor").value,
    bgColor: document.querySelector("#uiBgColor").value,
    width: document.querySelector("#uiWidth").value,
    density: document.querySelector("#uiDensity").value,
    radius: Number(document.querySelector("#uiRadius").value),
    chartHeight: Number(document.querySelector("#uiChartHeight").value),
  };
}

function renderUiModuleToggles() {
  const root = document.querySelector("#uiModuleToggles");
  if (!root || root.dataset.ready) return;
  root.innerHTML = Object.entries(uiModuleNames)
    .map(
      ([key, name]) => `
        <label>
          <input type="checkbox" value="${key}" ${window.uiSettings.hiddenModules.includes(key) ? "" : "checked"}>
          ${t(name)}
        </label>
      `
    )
    .join("");
  root.dataset.ready = "1";
  root.querySelectorAll("input").forEach((input) => {
    input.addEventListener("change", () => {
      const visible = [...root.querySelectorAll("input:checked")].map((item) => item.value);
      window.uiSettings.hiddenModules = Object.keys(uiModuleNames).filter((key) => !visible.includes(key));
      applyUiSettings(window.uiSettings);
      renderMainChart();
      renderSubjectChart(window.currentAnalysis.subjects);
      renderClassChart(window.currentAnalysis.classes);
      renderDistributionChart(window.currentAnalysis.distribution);
    });
  });
}

function getComponentConfig() {
  const rows = [...document.querySelectorAll("#componentEditor .component-row")];
  const components = rows
    .map((row) => ({
      name: row.querySelector("[data-component-name]").value.trim(),
      weight: Number(row.querySelector("[data-component-weight]").value),
    }))
    .filter((item) => item.name);
  return components.length ? components : [...defaultComponents];
}

function getComponentTotal() {
  return getComponentConfig().reduce((sum, item) => sum + Number(item.weight || 0), 0);
}

function assertValidComponentConfig() {
  const components = getComponentConfig();
  const total = getComponentTotal();
  if (!components.length) {
    alert("请至少保留一个记分项目");
    return false;
  }
  if (components.some((item) => Number.isNaN(item.weight) || item.weight < 0)) {
    alert("记分项目占比必须是非负数字");
    return false;
  }
  if (Math.abs(total - 100) > 0.01) {
    alert(`当前记分项目占比合计为 ${total}%，请调整为 100%`);
    return false;
  }
  return true;
}

function renderComponentEditor(components = null) {
  const root = document.querySelector("#componentEditor");
  if (!root) return;
  if (root.dataset.ready && !components) {
    updateComponentTotalHint();
    return;
  }
  const items = components || window.componentConfig || defaultComponents;
  window.componentConfig = items;
  root.innerHTML = items
    .map(
      (item, index) => `
        <div class="component-row">
          <input data-component-name value="${item.name}" aria-label="记分项目名称">
          <input data-component-weight type="number" min="0" max="100" step="1" value="${item.weight}" aria-label="占比">
          <span>%</span>
          <button type="button" data-remove-component="${index}">删除</button>
        </div>
      `
    )
    .join("");
  root.dataset.ready = "1";
  root.querySelectorAll("input").forEach((input) => {
    input.addEventListener("input", () => {
      window.componentConfig = getComponentConfig();
      updateComponentTotalHint();
    });
  });
  root.querySelectorAll("[data-remove-component]").forEach((button) => {
    button.addEventListener("click", () => {
      const next = getComponentConfig().filter((_, index) => index !== Number(button.dataset.removeComponent));
      renderComponentEditor(next.length ? next : defaultComponents);
    });
  });
  updateComponentTotalHint();
}

function updateComponentTotalHint() {
  const hint = document.querySelector("#componentTotalHint");
  if (!hint) return;
  const total = getComponentTotal();
  const firstComponent = getComponentConfig()[0]?.name || "平时分";
  hint.textContent = `当前占比合计 ${total}%。上传分项 CSV 时列名写成“课程-项目”，例如“高等数学-${firstComponent}”。`;
  hint.classList.toggle("warning", Math.abs(total - 100) > 0.01);
}

function buildMarkdownReport(analysis, template = getReportTemplate()) {
  const lines = [`# ${reportTitle(template)}`, ""];
  buildAutoSummary(analysis).forEach((line) => lines.push(`- ${line}`));
  lines.push("");
  if (template === "brief") {
    appendReportSection(lines, "核心结论", buildAutoSummary(analysis));
    appendReportSection(lines, "重点建议", analysis.teacherActions || []);
    return lines.join("\n");
  }
  if (template === "parent") {
    appendReportSection(lines, "总体情况", [
      `本次共分析 ${analysis.summary.studentCount} 名学生，整体均分 ${analysis.summary.overallAverage}。`,
      `建议家长重点关注孩子的薄弱科目和阶段目标。`,
    ]);
    appendReportSection(lines, "学生建议", (analysis.profiles || []).slice(0, 5).map((profile) => `${profile.name}：${profile.studyPlan[0]}`));
    return lines.join("\n");
  }
  if (template === "defense") {
    appendReportSection(lines, "项目亮点", [
      "零第三方依赖，python app.py 即可运行。",
      "支持中小学科目、大学课程、过程性成绩和大规模数据。",
      "覆盖导入、统计、图表、诊断、画像、预警、历史和报告导出。",
    ]);
  }
  analysis.reportSections.forEach((section) => appendReportSection(lines, section.title, section.lines));
  return lines.join("\n");
}

function appendReportSection(lines, title, items) {
  lines.push(`## ${title}`);
  (items && items.length ? items : ["暂无数据。"]).forEach((line) => lines.push(`- ${line}`));
  lines.push("");
}

function getReportTemplate() {
  return document.querySelector("#reportTemplate")?.value || localStorage.getItem(reportTemplateKey) || "teacher";
}

function reportTitle(template) {
  return {
    teacher: "EduInsight 学情诊断报告",
    brief: "EduInsight 简洁摘要报告",
    defense: "EduInsight 项目答辩报告",
    parent: "EduInsight 学生发展建议报告",
  }[template] || "EduInsight 学情诊断报告";
}

function buildAutoSummary(analysis) {
  const weakest = analysis.subjectDiagnostics?.[0];
  const bestClass = analysis.classDiagnostics?.[0];
  const riskRate = Math.round((analysis.summary.riskCount / Math.max(analysis.summary.studentCount, 1)) * 100);
  return [
    `本次数据包含 ${analysis.summary.studentCount} 名学生、${analysis.summary.classCount} 个班级、${analysis.summary.subjectCount} 门课程。`,
    `整体均分 ${analysis.summary.overallAverage}，风险学生 ${analysis.summary.riskCount} 人，占比约 ${riskRate}%。`,
    weakest ? `当前最需要关注的科目是 ${weakest.subject}，均分 ${weakest.average}。` : "当前科目数据较少。",
    bestClass ? `综合表现较好的班级是 ${bestClass.className}，均分 ${bestClass.average}。` : "当前班级数据较少。",
    "建议优先查看预警中心和学生画像，再结合报告中心形成教学跟进计划。",
  ];
}

function getSelectedExportParts() {
  const checked = [...document.querySelectorAll("#exportOptions input:checked")].map((input) => input.value);
  return checked.length ? checked : ["report"];
}

function privacyExportEnabled() {
  return Boolean(document.querySelector("#privacyExport")?.checked);
}

function buildPrivacyMap(analysis) {
  return new Map(
    (analysis.students || []).map((student, index) => [
      student.studentId,
      { studentId: `ID-${String(index + 1).padStart(4, "0")}`, name: `学生${String(index + 1).padStart(3, "0")}` },
    ])
  );
}

function anonymizeReportText(text, analysis) {
  if (!privacyExportEnabled()) return text;
  const privacyMap = buildPrivacyMap(analysis);
  let result = text;
  (analysis.students || []).forEach((student) => {
    const safe = privacyMap.get(student.studentId);
    if (!safe) return;
    result = result.replaceAll(student.studentId, safe.studentId).replaceAll(student.name, safe.name);
  });
  return result;
}

function buildSelectedJsonExport(analysis) {
  const parts = getSelectedExportParts();
  const privacyMap = buildPrivacyMap(analysis);
  const privacy = privacyExportEnabled();
  const payload = {
    datasetName: analysis.datasetName || window.datasetName || "当前数据集",
    selectedSubjects: window.selectedSubjects,
    exportedAt: new Date().toLocaleString(),
  };
  if (parts.includes("summary")) payload.summary = analysis.summary;
  if (parts.includes("subjects")) {
    payload.subjects = analysis.subjects.filter((item) => window.selectedSubjects.includes(item.subject));
  }
  if (parts.includes("classes")) payload.classes = analysis.classes;
  if (parts.includes("risks")) {
    payload.risks = analysis.risks.map((risk) => {
      if (!privacy) return risk;
      const safe = privacyMap.get(risk.studentId) || { studentId: "ID-UNKNOWN", name: "学生" };
      return { ...risk, studentId: safe.studentId, name: safe.name };
    });
  }
  if (parts.includes("students")) {
    payload.students = analysis.students.map((student) => ({
      rank: student.rank,
      studentId: privacy ? privacyMap.get(student.studentId).studentId : student.studentId,
      name: privacy ? privacyMap.get(student.studentId).name : student.name,
      className: student.className,
      scores: Object.fromEntries(window.selectedSubjects.map((subject) => [subject, student.scores[subject]])),
      total: student.total,
      average: student.average,
    }));
  }
  if (parts.includes("report")) payload.reportMarkdown = anonymizeReportText(buildMarkdownReport(analysis), analysis);
  return JSON.stringify(payload, null, 2);
}

function buildStudentCsvExport(analysis) {
  const privacyMap = buildPrivacyMap(analysis);
  const privacy = privacyExportEnabled();
  const header = ["排名", "学号", "姓名", "班级", ...window.selectedSubjects, "总分", "均分"];
  const rows = analysis.students.map((student) => [
    student.rank,
    privacy ? privacyMap.get(student.studentId).studentId : student.studentId,
    privacy ? privacyMap.get(student.studentId).name : student.name,
    student.className,
    ...window.selectedSubjects.map((subject) => student.scores[subject]),
    student.total,
    student.average,
  ]);
  return [header, ...rows].map((row) => row.map(csvCell).join(",")).join("\n") + "\n";
}

function csvCell(value) {
  const text = String(value ?? "");
  return /[",\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

function loadHistoryRecords() {
  try {
    return JSON.parse(localStorage.getItem(historyStorageKey) || "[]");
  } catch {
    return [];
  }
}

function saveHistoryRecords(records) {
  localStorage.setItem(historyStorageKey, JSON.stringify(records.slice(0, 30)));
}

function createHistorySnapshot(name, analysis) {
  return {
    id: `history-${Date.now()}`,
    name: name || analysis.datasetName || window.datasetName || "未命名分析",
    savedAt: new Date().toLocaleString(),
    datasetName: analysis.datasetName || window.datasetName || "当前数据集",
    summary: analysis.summary,
    riskSummary: analysis.riskSummary,
    subjects: analysis.subjects,
    classes: analysis.classes,
    subjectNames: analysis.subjectNames,
    rules: analysis.rules,
    chartData: analysis.chartData,
    reportSections: analysis.reportSections,
    scoreComponentInfo: analysis.scoreComponentInfo,
  };
}

function saveCurrentHistory() {
  const name = document.querySelector("#historyName").value.trim() || `${window.datasetName || "分析"} ${new Date().toLocaleString()}`;
  const records = loadHistoryRecords();
  records.unshift(createHistorySnapshot(name, window.currentAnalysis));
  saveHistoryRecords(records);
  document.querySelector("#historyName").value = "";
  renderHistoryCenter();
  showToast("当前分析已保存到历史记录");
}

function renderHistoryCenter() {
  const list = document.querySelector("#historyList");
  if (!list) return;
  const records = loadHistoryRecords();
  renderHistoryList(records);
  renderHistorySelectors(records);
  renderHistoryCompare(records);
}

function renderHistoryList(records) {
  const list = document.querySelector("#historyList");
  if (!records.length) {
    list.innerHTML = '<div class="empty">还没有历史记录，点击“保存当前分析”即可保存。</div>';
    return;
  }
  list.innerHTML = records
    .map(
      (record) => `
        <article class="history-card">
          <strong>${record.name}</strong>
          <p>${record.savedAt} · ${record.summary.studentCount} 人 · ${record.summary.classCount} 班 · 均分 ${record.summary.overallAverage}</p>
          <p>风险 ${record.summary.riskCount} 人，高风险 ${record.summary.highRiskCount} 人。</p>
          <div>
            <button type="button" data-load-history="${record.id}">加载记录</button>
            <button type="button" data-delete-history="${record.id}">删除</button>
          </div>
        </article>
      `
    )
    .join("");
  list.querySelectorAll("[data-load-history]").forEach((button) => {
    button.addEventListener("click", () => loadHistoryRecord(button.dataset.loadHistory));
  });
  list.querySelectorAll("[data-delete-history]").forEach((button) => {
    button.addEventListener("click", () => deleteHistoryRecord(button.dataset.deleteHistory));
  });
}

function renderHistorySelectors(records) {
  const base = document.querySelector("#compareBase");
  const target = document.querySelector("#compareTarget");
  const options = records.map((record) => `<option value="${record.id}">${record.name}</option>`).join("");
  [base, target].forEach((select, index) => {
    const previous = select.value;
    select.innerHTML = options || '<option value="">暂无记录</option>';
    if (records.some((record) => record.id === previous)) {
      select.value = previous;
    } else if (records[index]) {
      select.value = records[index].id;
    }
    select.onchange = () => renderHistoryCompare(loadHistoryRecords());
  });
}

function renderHistoryCompare(records) {
  const root = document.querySelector("#historyCompare");
  if (!root) return;
  const base = records.find((record) => record.id === document.querySelector("#compareBase").value);
  const target = records.find((record) => record.id === document.querySelector("#compareTarget").value);
  if (!base || !target || base.id === target.id) {
    root.innerHTML = '<div class="empty">请选择两条不同历史记录进行对比。</div>';
    return;
  }
  const subjectDelta = compareByKey(base.subjects, target.subjects, "subject", "average").slice(0, 6);
  const classDelta = compareByKey(base.classes, target.classes, "className", "average").slice(0, 6);
  root.innerHTML = `
    <article class="compare-card">
      <strong>${base.name} → ${target.name}</strong>
      <p>总体均分：${base.summary.overallAverage} → ${target.summary.overallAverage} ${formatDelta(target.summary.overallAverage - base.summary.overallAverage)}</p>
      <p>风险人数：${base.summary.riskCount} → ${target.summary.riskCount} ${formatDelta(target.summary.riskCount - base.summary.riskCount, true)}</p>
      <p>高风险：${base.summary.highRiskCount} → ${target.summary.highRiskCount} ${formatDelta(target.summary.highRiskCount - base.summary.highRiskCount, true)}</p>
    </article>
    <article class="compare-card">
      <strong>科目均分变化</strong>
      ${subjectDelta.map((item) => `<p>${item.name}：${item.from} → ${item.to} ${formatDelta(item.delta)}</p>`).join("") || "<p>没有共同科目。</p>"}
    </article>
    <article class="compare-card">
      <strong>班级均分变化</strong>
      ${classDelta.map((item) => `<p>${item.name}：${item.from} → ${item.to} ${formatDelta(item.delta)}</p>`).join("") || "<p>没有共同班级。</p>"}
    </article>
  `;
  renderHistoryTrend(records);
}

function renderHistoryTrend(records) {
  const root = document.querySelector("#historyTrend");
  if (!root) return;
  const recent = records.slice(0, 6).reverse();
  if (recent.length < 2) {
    root.innerHTML = '<div class="empty">保存至少两条记录后，可显示历史趋势。</div>';
    return;
  }
  const avgLine = recent.map((record) => `${record.name}: ${record.summary.overallAverage}`).join(" → ");
  const riskLine = recent.map((record) => `${record.name}: ${record.summary.riskCount}`).join(" → ");
  root.innerHTML = `
    <article class="compare-card">
      <strong>历史趋势</strong>
      <p>总体均分：${avgLine}</p>
      <p>风险人数：${riskLine}</p>
    </article>
  `;
}

function buildHistoryCompareReport() {
  const records = loadHistoryRecords();
  const base = records.find((record) => record.id === document.querySelector("#compareBase")?.value);
  const target = records.find((record) => record.id === document.querySelector("#compareTarget")?.value);
  if (!base || !target || base.id === target.id) return "# 历史对比报告\n\n请先选择两条不同历史记录。\n";
  const lines = ["# EduInsight 历史对比报告", "", `- 基准记录：${base.name}`, `- 对比记录：${target.name}`, ""];
  lines.push("## 核心变化");
  lines.push(`- 总体均分：${base.summary.overallAverage} → ${target.summary.overallAverage}`);
  lines.push(`- 风险人数：${base.summary.riskCount} → ${target.summary.riskCount}`);
  lines.push(`- 高风险人数：${base.summary.highRiskCount} → ${target.summary.highRiskCount}`);
  lines.push("");
  lines.push("## 科目变化");
  compareByKey(base.subjects, target.subjects, "subject", "average").slice(0, 8).forEach((item) => {
    lines.push(`- ${item.name}: ${item.from} → ${item.to} (${item.delta > 0 ? "+" : ""}${item.delta})`);
  });
  return lines.join("\n");
}

function compareByKey(baseItems, targetItems, key, valueKey) {
  const targetMap = new Map(targetItems.map((item) => [item[key], item]));
  return baseItems
    .filter((item) => targetMap.has(item[key]))
    .map((item) => {
      const target = targetMap.get(item[key]);
      const delta = Number((target[valueKey] - item[valueKey]).toFixed(1));
      return { name: item[key], from: item[valueKey], to: target[valueKey], delta };
    })
    .sort((a, b) => Math.abs(b.delta) - Math.abs(a.delta));
}

function formatDelta(delta, inverse = false) {
  const value = Number(delta.toFixed ? delta.toFixed(1) : delta);
  const good = inverse ? value < 0 : value > 0;
  const bad = inverse ? value > 0 : value < 0;
  const className = good ? "delta-up" : bad ? "delta-down" : "";
  const sign = value > 0 ? "+" : "";
  return `<span class="${className}">(${sign}${value})</span>`;
}

function loadHistoryRecord(id) {
  const record = loadHistoryRecords().find((item) => item.id === id);
  if (!record) return;
  window.datasetName = `历史：${record.name}`;
  window.currentAnalysis = {
    ...record,
    students: [],
    profiles: [],
    risks: [],
    teacherActions: record.reportSections?.find((section) => section.title === "教师行动建议")?.lines || [],
    honorRoll: [],
    improvementTargets: [],
    classDiagnostics: record.classes.map((item, index) => ({
      rank: index + 1,
      className: item.className,
      studentCount: item.studentCount,
      average: item.average,
      passRate: item.passRate,
      topStudent: item.topStudent,
      riskCount: 0,
      highRiskCount: 0,
      weakSubject: Object.entries(item.subjectAverages || {}).sort((a, b) => a[1] - b[1])[0]?.[0] || "-",
      weakAverage: Object.entries(item.subjectAverages || {}).sort((a, b) => a[1] - b[1])[0]?.[1] || 0,
      strongSubject: Object.entries(item.subjectAverages || {}).sort((a, b) => b[1] - a[1])[0]?.[0] || "-",
      strongAverage: Object.entries(item.subjectAverages || {}).sort((a, b) => b[1] - a[1])[0]?.[1] || 0,
      advice: "历史快照仅保留汇总信息，如需学生明细请重新分析原始 CSV。",
    })),
    subjectDiagnostics: record.subjects.map((item) => ({ ...item, weakStudents: [], excellentStudents: [], advice: "历史快照科目汇总。" })),
    subjectInsights: record.subjects,
    distribution: record.chartData?.scoreDistribution?.labels.map((range, index) => ({ range, count: record.chartData.scoreDistribution.values[index] })) || [],
    scale: { studentCount: record.summary.studentCount, returnedStudents: 0, returnedProfiles: 0, returnedRisks: 0, isLargeDataset: false },
  };
  window.selectedSubjects = record.subjectNames || record.subjects.map((item) => item.subject);
  renderAll(window.currentAnalysis);
  showToast("已加载历史快照");
}

function deleteHistoryRecord(id) {
  saveHistoryRecords(loadHistoryRecords().filter((record) => record.id !== id));
  renderHistoryCenter();
  showToast("历史记录已删除");
}

function clearHistoryRecords() {
  if (!confirm("确定清空所有历史记录吗？")) return;
  localStorage.removeItem(historyStorageKey);
  renderHistoryCenter();
  showToast("历史记录已清空");
}

function loadDocs() {
  try {
    return JSON.parse(localStorage.getItem(docStorageKey) || "[]");
  } catch {
    return [];
  }
}

function saveDocs(docs) {
  localStorage.setItem(docStorageKey, JSON.stringify(docs.slice(0, 20)));
}

function loadQaHistory() {
  try {
    return JSON.parse(localStorage.getItem(qaHistoryKey) || "[]");
  } catch {
    return [];
  }
}

function saveQaHistory(items) {
  localStorage.setItem(qaHistoryKey, JSON.stringify(items.slice(0, 30)));
}

function splitTextIntoChunks(text, size = 220) {
  const clean = text.replace(/\r/g, "").split("\n").map((line) => line.trim()).filter(Boolean).join("\n");
  const chunks = [];
  for (let index = 0; index < clean.length; index += size) {
    chunks.push(clean.slice(index, index + size));
  }
  return chunks.filter(Boolean);
}

function createDoc(name, text) {
  return {
    id: `doc-${Date.now()}-${Math.random().toString(16).slice(2)}`,
    name,
    addedAt: new Date().toLocaleString(),
    text,
    chunks: splitTextIntoChunks(text),
  };
}

function renderDocCenter() {
  const docList = document.querySelector("#docList");
  if (!docList) return;
  const docs = loadDocs();
  renderDocList(docs);
  renderChunkList(docs);
  renderQaHistory();
}

function renderDocList(docs) {
  const root = document.querySelector("#docList");
  root.innerHTML = docs.length
    ? docs.map((doc) => `
      <article class="doc-card">
        <strong>${doc.name}</strong>
        <p>${doc.addedAt} · ${doc.chunks.length} 个文本块 · ${doc.text.length} 字</p>
        <button type="button" data-delete-doc="${doc.id}">删除</button>
      </article>
    `).join("")
    : '<div class="empty">还没有文档。可以上传 txt/md/csv，或直接粘贴文本。</div>';
  root.querySelectorAll("[data-delete-doc]").forEach((button) => {
    button.addEventListener("click", () => {
      saveDocs(loadDocs().filter((doc) => doc.id !== button.dataset.deleteDoc));
      renderDocCenter();
      showToast("文档已删除");
    });
  });
}

function renderChunkList(docs) {
  const root = document.querySelector("#chunkList");
  const chunks = docs.flatMap((doc) => doc.chunks.map((chunk, index) => ({ doc, chunk, index }))).slice(0, 8);
  root.innerHTML = chunks.length
    ? chunks.map((item) => `<section><b>${item.doc.name} #${item.index + 1}</b><p>${item.chunk.slice(0, 100)}${item.chunk.length > 100 ? "..." : ""}</p></section>`).join("")
    : '<div class="empty">文本切分结果会显示在这里。</div>';
}

function answerDocQuestion(question) {
  const docs = loadDocs();
  const terms = question.toLowerCase().split(/[\s，,。？?：:；;、]+/).filter((term) => term.length >= 2);
  const chunks = docs.flatMap((doc) => doc.chunks.map((chunk, index) => ({ doc, chunk, index })));
  const scored = chunks.map((item) => {
    const text = item.chunk.toLowerCase();
    const score = terms.reduce((sum, term) => sum + (text.includes(term) ? 2 : 0), 0)
      + (question.includes("功能") && item.chunk.includes("功能") ? 3 : 0)
      + (question.includes("测试") && item.chunk.includes("测试") ? 3 : 0)
      + (question.includes("课程") && item.chunk.includes("课程") ? 3 : 0);
    return { ...item, score };
  }).filter((item) => item.score > 0).sort((a, b) => b.score - a.score).slice(0, 3);
  if (!scored.length) {
    return {
      answer: "没有在当前文档库中找到足够相关的内容。可以先载入项目说明样例，或上传包含相关信息的文档。",
      sources: [],
    };
  }
  const answer = scored.map((item) => item.chunk).join("\n").slice(0, 520);
  return {
    answer: `根据已上传文档，可以概括为：${answer}`,
    sources: scored.map((item) => `${item.doc.name} #${item.index + 1}`),
  };
}

function askQuestion() {
  const input = document.querySelector("#qaQuestion");
  const question = input.value.trim();
  if (!question) {
    alert("请先输入问题");
    return;
  }
  const result = answerDocQuestion(question);
  document.querySelector("#qaAnswer").innerHTML = `
    <strong>回答</strong>
    <p>${result.answer}</p>
    <b>引用来源</b>
    <p>${result.sources.length ? result.sources.join("；") : "暂无引用"}</p>
  `;
  const history = loadQaHistory();
  history.unshift({ id: `qa-${Date.now()}`, question, answer: result.answer, sources: result.sources, time: new Date().toLocaleString() });
  saveQaHistory(history);
  renderQaHistory();
}

function renderQaHistory() {
  const root = document.querySelector("#qaHistory");
  if (!root) return;
  const history = loadQaHistory();
  root.innerHTML = history.length
    ? history.slice(0, 8).map((item) => `
      <article class="qa-item">
        <strong>${item.question}</strong>
        <p>${item.answer.slice(0, 160)}${item.answer.length > 160 ? "..." : ""}</p>
        <span>引用：${item.sources.join("；") || "暂无"} · ${item.time}</span>
      </article>
    `).join("")
    : '<div class="empty">暂无问答历史。</div>';
}

function addProjectDocs() {
  const docs = loadDocs();
  const projectText = [
    "EduInsight 学情诊断工作台支持 CSV 上传、数据校验、图表中心、班级诊断、科目诊断、学生画像、预警中心、历史记录和报告导出。",
    "课程要求包括源码可运行、PPT 必须有、资料完整，路演需要说明 Who、Why、What、How，并体现实用性和创新性。",
    "测试项目时应打开 run_demo.bat，访问 http://127.0.0.1:5000/，上传正常样例和错误样例，运行 python -m unittest discover -s tests。",
    "文档问答中心演示文档上传、文本切分、问答接口、引用来源、多文件管理和问答历史；登录、权限、多用户和云部署属于正式版扩展方向。",
  ].join("\n");
  docs.unshift(createDoc("项目说明样例.md", projectText));
  saveDocs(docs);
  renderDocCenter();
  showToast("已载入项目说明样例");
}

function renderReportPreview(analysis) {
  const select = document.querySelector("#reportTemplate");
  if (select && !select.dataset.ready) {
    select.value = localStorage.getItem(reportTemplateKey) || "teacher";
    select.onchange = () => {
      localStorage.setItem(reportTemplateKey, select.value);
      renderReportPreview(window.currentAnalysis);
    };
    select.dataset.ready = "1";
  }
  document.querySelector("#reportPreview").textContent = buildMarkdownReport(analysis);
}

function downloadTextFile(filename, content, type = "text/plain;charset=utf-8") {
  const shouldAddBom = filename.toLowerCase().endsWith(".csv") || type.toLowerCase().includes("text/csv");
  const blob = new Blob([shouldAddBom ? "\ufeff" : "", content], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}

function showToast(message) {
  const toast = document.querySelector("#toast");
  toast.textContent = message;
  toast.classList.add("show");
  window.clearTimeout(window.toastTimer);
  window.toastTimer = window.setTimeout(() => toast.classList.remove("show"), 1800);
}

async function loadExampleDataset(key) {
  if (!assertValidRules()) return;
  const query = appendRulesToQuery(new URLSearchParams());
  const response = await fetch(`/api/example/${key}?${query.toString()}`);
  const payload = await response.json();
  if (!response.ok) {
    alert(payload.error || "样例数据加载失败");
    return;
  }
  window.datasetName = payload.datasetName || payload.datasetFile || "演示样例";
  window.lastLoadAction = () => loadExampleDataset(key);
  window.currentAnalysis = payload;
  renderAll(payload);
  showToast(`已切换：${window.datasetName}`);
}

async function loadGeneratedDataset(size) {
  if (!assertValidRules()) return;
  showToast(`正在生成并分析 ${size} 人数据...`);
  const query = appendRulesToQuery(new URLSearchParams());
  const response = await fetch(`/api/generate/${size}?${query.toString()}`);
  const payload = await response.json();
  if (!response.ok) {
    alert(payload.error || "生成数据失败");
    return;
  }
  window.datasetName = payload.datasetName || `${size} 人压力演示数据`;
  window.lastLoadAction = () => loadGeneratedDataset(size);
  window.currentAnalysis = payload;
  renderAll(payload);
  showToast(`已完成 ${size} 人数据分析`);
}

async function loadCustomGeneratedDataset() {
  if (!assertValidComponentConfig()) return;
  if (!assertValidRules()) return;
  const size = document.querySelector("#customSize").value || "200";
  const classes = document.querySelector("#customClasses").value || "4";
  const subjects = document.querySelector("#customSubjects").value || window.subjects.join(",");
  const profile = document.querySelector("#customProfile").value || "balanced";
  const componentMode = document.querySelector("#customComponentMode").value || "final";
  const components = getComponentConfig().map((item) => `${item.name}:${item.weight}`).join(",");
  const query = appendRulesToQuery(new URLSearchParams({ size, classes, subjects, profile, componentMode, components }));
  showToast("正在生成自定义数据...");
  const response = await fetch(`/api/custom-generate?${query.toString()}`);
  const payload = await response.json();
  if (!response.ok) {
    alert(payload.error || "自定义数据生成失败");
    return;
  }
  window.datasetName = payload.datasetName || "自定义生成数据";
  window.lastLoadAction = loadCustomGeneratedDataset;
  window.selectedSubjects = payload.subjectNames || payload.subjects.map((item) => item.subject);
  window.currentAnalysis = payload;
  renderAll(payload);
  showToast("自定义数据已生成");
}

function buildCustomGenerateQuery() {
  const size = document.querySelector("#customSize").value || "200";
  const classes = document.querySelector("#customClasses").value || "4";
  const subjects = document.querySelector("#customSubjects").value || window.subjects.join(",");
  const profile = document.querySelector("#customProfile").value || "balanced";
  const componentMode = document.querySelector("#customComponentMode").value || "final";
  const components = getComponentConfig().map((item) => `${item.name}:${item.weight}`).join(",");
  return appendRulesToQuery(new URLSearchParams({ size, classes, subjects, profile, componentMode, components }));
}

document.querySelector("#uploadForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  await analyzeSelectedFile();
});

async function analyzeSelectedFile() {
  const file = document.querySelector("#scoreFile").files[0];
  if (!file) {
    alert("请先选择 CSV 文件");
    return false;
  }
  if (!assertValidComponentConfig()) return false;
  if (!assertValidRules()) return false;

  const csvText = await file.text();
  showLocalCsvCheck(csvText, file.name);
  const response = await fetch("/api/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ csvText, components: getComponentConfig(), rules: getAnalysisRules() }),
  });
  const payload = await response.json();
  if (!response.ok) {
    alert(payload.error || "分析失败");
    return;
  }
  window.datasetName = file.name;
  window.lastUploadedCsvText = csvText;
  window.lastLoadAction = () => analyzeCsvTextAgain(file.name, window.lastUploadedCsvText);
  window.currentAnalysis = payload;
  renderAll(payload);
  showToast(`已分析：${file.name}`);
  return true;
}

function showLocalCsvCheck(csvText, name) {
  const root = document.querySelector("#dataCheckGrid");
  if (!root) return;
  const lines = csvText.replace(/^\ufeff/, "").split(/\r?\n/).filter(Boolean);
  const headers = (lines[0] || "").split(",");
  root.innerHTML = `
    <section><b>本地预检查</b><p>${name} 已读取，约 ${Math.max(lines.length - 1, 0)} 行数据。</p></section>
    <section><b>表头识别</b><p>${headers.slice(0, 12).join("、")}${headers.length > 12 ? " 等" : ""}</p></section>
    <section><b>下一步</b><p>正在提交后端校验成绩范围、数字格式和分项完整性。</p></section>
  `;
}

async function analyzeCsvTextAgain(name, csvText) {
  if (!assertValidComponentConfig() || !assertValidRules()) return false;
  const response = await fetch("/api/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ csvText, components: getComponentConfig(), rules: getAnalysisRules() }),
  });
  const payload = await response.json();
  if (!response.ok) {
    alert(payload.error || "分析失败");
    return false;
  }
  window.datasetName = name;
  window.currentAnalysis = payload;
  renderAll(payload);
  showToast("已按新规则重算");
  return true;
}

document.querySelector("#exportReport").addEventListener("click", () => {
  const format = document.querySelector("#exportFormat")?.value || "markdown";
  if (format === "json") {
    downloadTextFile("EduInsight导出数据.json", buildSelectedJsonExport(window.currentAnalysis), "application/json;charset=utf-8");
  } else if (format === "csv") {
    downloadTextFile("EduInsight学生成绩表.csv", buildStudentCsvExport(window.currentAnalysis), "text/csv;charset=utf-8");
  } else {
    const report = anonymizeReportText(buildMarkdownReport(window.currentAnalysis), window.currentAnalysis);
    downloadTextFile(`${reportTitle(getReportTemplate())}.md`, report, "text/markdown;charset=utf-8");
  }
  showToast(privacyExportEnabled() ? "已完成隐私保护导出" : "已按当前选择导出");
});

document.querySelector("#downloadTemplate").addEventListener("click", () => {
  if (!assertValidComponentConfig()) return;
  const componentInfo = window.currentAnalysis.scoreComponentInfo || {};
  const wantsComponentTemplate = componentInfo.enabled || document.querySelector("#customComponentMode")?.value === "component";
  if (wantsComponentTemplate) {
    const subjects = componentInfo.enabled
      ? componentInfo.subjects.map((item) => item.subject)
      : (document.querySelector("#customSubjects").value || window.subjects.join(",")).replaceAll("，", ",").split(",").map((item) => item.trim()).filter(Boolean);
    const components = getComponentConfig();
    const header = [
      "学号",
      "姓名",
      "班级",
      ...subjects.flatMap((subject) => components.map((component) => `${subject}-${component.name}`)),
    ].join(",");
    const example = ["20260001", "示例学生", "示例1班", ...subjects.flatMap(() => components.map(() => 85))].join(",");
    downloadTextFile("过程性成绩模板.csv", `${header}\n${example}\n`, "text/csv;charset=utf-8");
  } else {
    const header = ["学号", "姓名", "班级", ...window.subjects].join(",");
    const example = ["20260001", "示例学生", "高一1班", ...window.subjects.map(() => 80)].join(",");
    downloadTextFile("成绩总评模板.csv", `${header}\n${example}\n`, "text/csv;charset=utf-8");
  }
  showToast("模板已下载");
});

document.querySelector("#copyReport").addEventListener("click", async () => {
  const report = buildMarkdownReport(window.currentAnalysis);
  try {
    await navigator.clipboard.writeText(report);
    showToast("报告已复制到剪贴板");
  } catch {
    const area = document.createElement("textarea");
    area.value = report;
    document.body.appendChild(area);
    area.select();
    document.execCommand("copy");
    area.remove();
    showToast("报告已复制到剪贴板");
  }
});

document.querySelector("#recommendChart").addEventListener("click", () => {
  window.chartType = recommendChartType(window.chartView);
  renderMainChart();
  showToast(`已推荐：${chartTypeName(window.chartType)}`);
});

document.querySelector("#downloadChartPng").addEventListener("click", () => {
  const canvas = document.querySelector("#mainChart");
  const link = document.createElement("a");
  link.download = `EduInsight-${window.chartView}-${window.chartType}.png`;
  link.href = canvas.toDataURL("image/png");
  link.click();
  showToast("图表图片已导出");
});

document.querySelector("#resetDemo").addEventListener("click", () => {
  window.chartType = "column";
  window.chartView = "subjectAverage";
  window.selectedSubjects = [...window.subjects];
  document.querySelector("#studentSearch").value = "";
  document.querySelector("#riskFilter").value = "all";
  document.querySelector("#classFilter").value = "all";
  renderAll(window.currentAnalysis);
  sessionStorage.removeItem(workspaceStateKey);
  if (document.body.dataset.page !== "overview") {
    window.location.href = "/";
    return;
  }
  document.querySelector("#overview").scrollIntoView({ behavior: "smooth" });
  showToast("演示状态已重置");
});

document.querySelector("#printReport").addEventListener("click", () => {
  window.print();
});

document.querySelector("#studentSearch").addEventListener("input", () => {
  renderStudents(window.currentAnalysis.students);
});

document.querySelector("#demoMode").addEventListener("click", () => {
  document.body.classList.toggle("demo-mode");
  document.querySelector("#overview")?.scrollIntoView({ behavior: "smooth" });
  showToast(document.body.classList.contains("demo-mode") ? "演示模式已开启" : "演示模式已关闭");
});

let chartResizeTimer = null;
window.addEventListener("resize", () => {
  clearTimeout(chartResizeTimer);
  chartResizeTimer = setTimeout(() => {
    if (window.currentAnalysis) {
      renderMainChart();
      renderSubjectChart(window.currentAnalysis.subjects);
      renderClassChart(window.currentAnalysis.classes);
      renderDistributionChart(window.currentAnalysis.distribution);
    }
  }, 120);
});

document.querySelectorAll("[data-example]").forEach((button) => {
  button.addEventListener("click", () => loadExampleDataset(button.dataset.example));
});

document.querySelectorAll("[data-generate]").forEach((button) => {
  button.addEventListener("click", () => loadGeneratedDataset(button.dataset.generate));
});

document.querySelectorAll("[data-subject-preset]").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelector("#customSubjects").value = button.dataset.subjectPreset;
    showToast("已填入科目预设");
  });
});

document.querySelector("#addComponent").addEventListener("click", () => {
  renderComponentEditor([...getComponentConfig(), { name: "新项目", weight: 0 }]);
});

document.querySelectorAll("[data-component-preset]").forEach((button) => {
  button.addEventListener("click", () => {
    const components = button.dataset.componentPreset.split(",").map((part) => {
      const [name, weight] = part.split(":");
      return { name, weight: Number(weight) };
    });
    renderComponentEditor(components);
    showToast("已填入记分项目预设");
  });
});

document.querySelector("#customGenerate").addEventListener("click", loadCustomGeneratedDataset);
document.querySelector("#downloadGeneratedCsv").addEventListener("click", () => {
  if (!assertValidComponentConfig() || !assertValidRules()) return;
  const query = buildCustomGenerateQuery();
  window.location.href = `/api/custom-csv?${query.toString()}`;
  showToast("正在下载生成的 CSV");
});

document.querySelector("#saveHistory").addEventListener("click", saveCurrentHistory);
document.querySelector("#clearHistory").addEventListener("click", clearHistoryRecords);
document.querySelector("#exportHistoryReport").addEventListener("click", () => {
  downloadTextFile("EduInsight历史对比报告.md", buildHistoryCompareReport(), "text/markdown;charset=utf-8");
});

document.querySelector("#docUpload").addEventListener("change", async (event) => {
  const docs = loadDocs();
  for (const file of event.target.files) {
    const text = await file.text();
    docs.unshift(createDoc(file.name, text));
  }
  saveDocs(docs);
  renderDocCenter();
  showToast("文档已加入知识库");
});

document.querySelector("#addPastedDoc").addEventListener("click", () => {
  const text = document.querySelector("#docPaste").value.trim();
  if (!text) {
    alert("请先粘贴文本");
    return;
  }
  const docs = loadDocs();
  docs.unshift(createDoc(`粘贴文档 ${new Date().toLocaleTimeString()}.md`, text));
  saveDocs(docs);
  document.querySelector("#docPaste").value = "";
  renderDocCenter();
  showToast("粘贴文本已切分入库");
});

document.querySelector("#addProjectDocs").addEventListener("click", addProjectDocs);
document.querySelector("#clearDocs").addEventListener("click", () => {
  localStorage.removeItem(docStorageKey);
  localStorage.removeItem(qaHistoryKey);
  renderDocCenter();
  showToast("文档库已清空");
});
document.querySelector("#askDocQuestion").addEventListener("click", askQuestion);
document.querySelectorAll("[data-qa-preset]").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelector("#qaQuestion").value = button.dataset.qaPreset;
    askQuestion();
  });
});

document.querySelectorAll("[data-rule-preset]").forEach((button) => {
  button.addEventListener("click", () => {
    setRulePreset(button.dataset.rulePreset);
    showToast("已切换分析规则预设");
  });
});

document.querySelector("#reanalyzeCurrent").addEventListener("click", () => {
  if (window.lastLoadAction) {
    window.lastLoadAction();
  } else {
    showToast("当前数据已按默认规则分析，可先切换样例或生成数据");
  }
});

["uiLanguage", "uiHeaderColor", "uiBlueColor", "uiGreenColor", "uiBgColor", "uiWidth", "uiDensity", "uiRadius", "uiChartHeight"].forEach((id) => {
  document.querySelector(`#${id}`).addEventListener("input", () => {
    window.uiSettings = readUiSettingsFromControls();
    applyUiSettings(window.uiSettings);
    if (id === "uiLanguage") {
      renderAll(window.currentAnalysis);
    } else {
      renderMainChart();
      renderSubjectChart(window.currentAnalysis.subjects);
      renderClassChart(window.currentAnalysis.classes);
      renderDistributionChart(window.currentAnalysis.distribution);
    }
  });
});

document.querySelector("#saveUiSettings").addEventListener("click", () => {
  saveUiSettings();
  showToast("界面设置已保存");
});

document.querySelector("#resetUiSettings").addEventListener("click", () => {
  localStorage.removeItem("eduInsightUiSettings");
  window.uiSettings = { ...defaultUiSettings };
  document.querySelector("#uiModuleToggles").dataset.ready = "";
  applyUiSettings(window.uiSettings);
  renderAll(window.currentAnalysis);
  showToast("界面设置已恢复默认");
});

document.querySelectorAll("[data-chart-type]").forEach((button) => {
  button.addEventListener("click", () => {
    window.chartType = button.dataset.chartType;
    renderMainChart();
  });
});

document.querySelectorAll("[data-demo-jump]").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelector(button.dataset.demoJump)?.scrollIntoView({ behavior: "smooth", block: "start" });
  });
});

document.querySelector("#quickDemo").addEventListener("click", () => loadExampleDataset("risk"));

document.querySelector("#scoreFile").addEventListener("change", () => {
  if (document.querySelector("#scoreFile").files[0]) {
    analyzeSelectedFile();
  }
});

document.querySelector("#quickHighRisk").addEventListener("click", () => {
  sessionStorage.setItem("eduInsightPendingRiskFilter", "high");
  window.location.href = "/students#risk-center";
});

document.querySelector("#quickReport").addEventListener("click", () => {
  window.location.href = "/reports";
});

window.addEventListener("resize", () => renderAll(window.currentAnalysis));

function showTemplateOpenWarning() {
  document.body.innerHTML = `
    <main class="template-warning">
      <section>
        <h1>请不要直接打开 templates/index.html</h1>
        <p>这是后端模板文件，直接用浏览器打开会缺少分析数据，看起来就会像乱码或半成品页面。</p>
        <h2>正确打开方式</h2>
        <ol>
          <li>打开项目文件夹：E:\\xmu\\大一小学期\\程序设计实践Azjs\\项目2</li>
          <li>双击 run_demo.bat，或在终端运行 python app.py</li>
          <li>浏览器打开 http://127.0.0.1:5000/</li>
        </ol>
      </section>
    </main>
  `;
}

if (!window.initialAnalysis || !window.initialAnalysis.summary) {
  showTemplateOpenWarning();
} else {
  initializePageNavigation();
  const restoredWorkspace = restoreWorkspaceState();
  window.datasetName = restoredWorkspace?.datasetName || "默认样例数据";
  window.currentAnalysis = restoredWorkspace?.analysis || window.initialAnalysis;
  window.uiSettings = loadUiSettings();
  window.chartType = "column";
  window.chartView = "subjectAverage";
  window.selectedSubjects = restoredWorkspace?.selectedSubjects || [];
  renderAll(window.currentAnalysis);
  if (sessionStorage.getItem("eduInsightPendingRiskFilter") === "high") {
    document.querySelector("#riskFilter").value = "high";
    document.querySelector("#classFilter").value = "all";
    renderRisks(window.currentAnalysis.risks);
    sessionStorage.removeItem("eduInsightPendingRiskFilter");
  }
  if (window.location.hash) {
    requestAnimationFrame(() => document.querySelector(window.location.hash)?.scrollIntoView({ block: "start" }));
  }
}
