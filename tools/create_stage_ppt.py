from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "EduInsight_上台演示PPT_最终汇报版.pptx"
TEAM_LINE = "组号：[请填写]  |  队长/汇报人：[请填写]  |  组员：[请填写]"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

FONT = "Microsoft YaHei"
INK = RGBColor(22, 33, 44)
MUTED = RGBColor(88, 104, 119)
NAVY = RGBColor(16, 43, 58)
TEAL = RGBColor(23, 116, 104)
BLUE = RGBColor(48, 102, 190)
GREEN = RGBColor(40, 137, 105)
AMBER = RGBColor(185, 112, 18)
RED = RGBColor(182, 68, 68)
BG = RGBColor(241, 246, 248)
SOFT = RGBColor(232, 241, 244)
WHITE = RGBColor(255, 255, 255)
LINE = RGBColor(214, 224, 231)


def set_bg(slide, color=BG):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def textbox(slide, text, x, y, w, h, size=14, color=INK, bold=False, align=None):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    p = frame.paragraphs[0]
    p.text = text
    p.font.name = FONT
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    if align is not None:
        p.alignment = align
    return box


def title(slide, main, sub=""):
    textbox(slide, main, 0.65, 0.34, 10.1, 0.48, 25, NAVY, True)
    if sub:
        textbox(slide, sub, 0.68, 0.88, 11.5, 0.38, 11, MUTED)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.68), Inches(1.25), Inches(1.0), Inches(0.05))
    bar.fill.solid()
    bar.fill.fore_color.rgb = GREEN
    bar.line.fill.background()


def footer(slide, idx):
    textbox(slide, f"{idx:02d}  |  EduInsight 学情诊断工作台", 0.65, 7.08, 4.4, 0.22, 8.5, MUTED)


def notes(slide, text):
    frame = slide.notes_slide.notes_text_frame
    frame.clear()
    frame.text = text.strip()


def card(slide, x, y, w, h, heading, lines, accent=BLUE):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = LINE
    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.08), Inches(h))
    strip.fill.solid()
    strip.fill.fore_color.rgb = accent
    strip.line.fill.background()
    textbox(slide, heading, x + 0.22, y + 0.13, w - 0.42, 0.30, 13.5, INK, True)
    body = slide.shapes.add_textbox(Inches(x + 0.22), Inches(y + 0.51), Inches(w - 0.42), Inches(h - 0.62))
    frame = body.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    for i, line in enumerate(lines):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.text = line
        p.font.name = FONT
        p.font.size = Pt(10.2)
        p.font.color.rgb = MUTED
        p.space_after = Pt(3.5)
    return shape


def bullet_box(slide, items, x, y, w, h, size=15, color=INK):
    body = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = body.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
    for i, item in enumerate(items):
        p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        p.text = item
        p.font.name = FONT
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.space_after = Pt(7)
    return body


def pill(slide, text, x, y, w, accent=BLUE):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.46))
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = LINE
    textbox(slide, text, x + 0.12, y + 0.10, w - 0.24, 0.25, 10.5, accent, True, PP_ALIGN.CENTER)


def slide_base(idx, main, sub=""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    title(slide, main, sub)
    footer(slide, idx)
    return slide


def cover():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, RGBColor(236, 244, 246))
    top = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.02))
    top.fill.solid()
    top.fill.fore_color.rgb = NAVY
    top.line.fill.background()
    textbox(slide, "EduInsight 学情诊断工作台", 0.82, 1.36, 8.9, 0.72, 36, NAVY, True)
    textbox(slide, "学生成绩分析 · 学情预警 · 多图表对比 · 文档问答 · 报告导出", 0.86, 2.15, 9.8, 0.35, 16, MUTED)
    textbox(slide, "程序设计实践课程项目展示", 0.88, 2.67, 4.6, 0.34, 14, INK, True)
    textbox(slide, TEAM_LINE, 0.88, 3.02, 11.5, 0.30, 11, TEAL, True)
    card(slide, 0.88, 3.52, 2.7, 1.32, "Who 我们与用户", ["团队信息见上方", "面向教学分析场景"], GREEN)
    card(slide, 3.86, 3.52, 2.7, 1.32, "Why 为什么", ["把成绩表转化为", "直观的分析结果"], BLUE)
    card(slide, 6.84, 3.52, 2.7, 1.32, "What 做什么", ["统计、图表、画像", "预警、问答和报告"], AMBER)
    card(slide, 9.82, 3.52, 2.7, 1.32, "How 怎么做", ["Python 标准库", "原生前端，本地运行"], RED)
    textbox(slide, "运行方式：python app.py  →  http://127.0.0.1:5000/", 0.9, 5.58, 6.8, 0.32, 12, MUTED)
    footer(slide, 1)
    notes(slide, """
各位老师、同学大家好。我们是第[请填写]组，队长/汇报人是[请填写]，组员有[请填写]。我们这次展示的项目叫 EduInsight 学情诊断工作台。
它不是一个静态网页，而是一个可以在本地运行、可以上传成绩表、可以生成图表和报告的数据分析系统。
我会按照 Who、Why、What、How 的顺序介绍，然后进行现场演示。
""")


def requirements():
    slide = slide_base(2, "课程要求与项目对应", "本项目围绕课程实践要求准备：源码可运行、功能较完整、材料可检查、现场可演示。")
    card(slide, 0.75, 1.55, 2.75, 1.50, "源码可运行", ["run_demo.bat", "python app.py", "浏览器本地访问"], GREEN)
    card(slide, 3.75, 1.55, 2.75, 1.50, "功能较完整", ["数据导入与校验", "统计、图表、诊断", "问答、历史、报告"], BLUE)
    card(slide, 6.75, 1.55, 2.75, 1.50, "材料可检查", ["README、PPT、讲稿", "测试指南、答辩问答", "项目报告草稿"], AMBER)
    card(slide, 9.75, 1.55, 2.75, 1.50, "展示有重点", ["需求背景", "设计实现", "现场验证", "测试与扩展"], RED)
    bullet_box(slide, [
        "选题方向：课程推荐的数据分析类项目，可对应学生成绩分析与学情诊断。",
        "展示对象：老师和同学都能理解，既说明应用价值，也说明程序设计实现思路。",
        "展示方式：现场打开系统、上传不同样例数据，验证分析结果是实时计算得到的。",
    ], 0.92, 3.42, 11.6, 1.80, 16)
    notes(slide, """
这一页主要说明项目和课程要求是对齐的。
课程要求源码能够运行、材料完整、路演时能讲清楚项目做给谁、为什么做、做了什么、怎么做。
所以我准备的不只是页面，还有测试样例、演示路线、项目报告和答辩问题。
""")


def why():
    slide = slide_base(3, "为什么做：让成绩数据更容易被理解", "成绩表提供了分数结果，但进一步分析后，才能看出班级、课程和学生个体的差异。")
    card(slide, 0.82, 1.58, 3.55, 3.75, "原始表格的局限", [
        "均分、排名、及格率需要重复计算",
        "班级之间和课程之间差异不够直观",
        "学生个人优势和薄弱项不容易定位",
        "分析结论不容易直接整理成报告",
    ], RED)
    card(slide, 4.88, 1.58, 3.55, 3.75, "项目希望解决", [
        "自动读取和校验 CSV 数据",
        "用多种图表呈现对比结果",
        "生成可解释的风险提示和学习建议",
        "把结果整理为可导出的 Markdown 报告",
    ], GREEN)
    card(slide, 8.94, 1.58, 3.15, 3.75, "课堂展示价值", [
        "同学能看懂数据分析流程",
        "老师能检查程序运行效果",
        "功能可以现场验证",
        "后续扩展方向清楚",
    ], BLUE)
    notes(slide, """
这一页不要说成系统替老师做判断，而是说辅助理解数据。
我的出发点是：成绩表里有很多信息，但手工看表很难快速发现差异。
系统把这些信息整理成指标、图表和报告，方便展示和进一步讨论。
""")


def overview():
    slide = slide_base(4, "系统总览：从数据到报告的闭环", "数据导入 → 统计分析 → 图表对比 → 风险诊断 → 学生画像 → 文档问答 → 报告导出。")
    modules = [
        ("总览中心", ["学生数、班级数、课程数", "均分、最高分、最低分、风险人数"], GREEN),
        ("图表中心", ["柱状图、折线图、饼图", "热力图、箱线图、气泡图等"], BLUE),
        ("班级分析", ["班级排名、短板课程", "风险人数、全科及格率"], AMBER),
        ("课程分析", ["课程均分、及格率、优秀率", "薄弱学生名单"], RED),
        ("学生画像", ["个人总分、排名、风险等级", "优势课程和薄弱课程"], BLUE),
        ("报告与问答", ["Markdown 报告导出", "文档上传、问答、引用来源"], GREEN),
    ]
    for i, (head, lines, accent) in enumerate(modules):
        card(slide, 0.75 + (i % 3) * 4.15, 1.52 + (i // 3) * 2.06, 3.55, 1.58, head, lines, accent)
    notes(slide, """
这里快速扫一遍功能模块。
我会强调系统是一个闭环：不是只做均分，而是从导入数据开始，到图表、诊断、个人画像，最后导出报告。
现场演示时可以按这个顺序走，不容易漏。
""")


def workflow():
    slide = slide_base(5, "数据处理流程", "项目内部按照固定流程处理数据，保证不同样例上传后都能重新计算。")
    steps = [
        ("1 数据输入", "CSV 文件或默认样例", GREEN),
        ("2 表头识别", "识别学号、姓名、班级、课程列", BLUE),
        ("3 数据校验", "检查缺列、非数字、分数范围", RED),
        ("4 指标计算", "均分、排名、及格率、优秀率", AMBER),
        ("5 规则诊断", "风险等级、短板课程、建议", BLUE),
        ("6 展示导出", "图表、表格、Markdown 报告", GREEN),
    ]
    for i, (head, desc, accent) in enumerate(steps):
        card(slide, 0.75 + (i % 3) * 4.15, 1.55 + (i // 3) * 2.0, 3.55, 1.48, head, [desc], accent)
    bullet_box(slide, [
        "优点一：流程清楚，方便向老师解释每一步做了什么。",
        "优点二：错误数据不会直接参与分析，而是返回明确提示。",
        "优点三：新增课程列后可以自动进入分析，不需要为每门课程单独写死逻辑。",
    ], 0.95, 5.55, 11.4, 0.95, 12.5)
    notes(slide, """
这一页讲实现流程。重点说系统不是把结果写死，而是每次上传都经过识别、校验、计算、诊断。
如果老师问怎么处理异常数据，可以指到第三步：缺列、非数字、超出范围会被拦截。
""")


def customization():
    slide = slide_base(6, "数据适应性：课程和计分方式可以扩展", "系统不固定在某几个中小学科目上，也支持大学课程和过程性成绩合成。")
    card(slide, 0.76, 1.54, 2.9, 3.65, "中小学课程", [
        "语文、数学、英语",
        "物理、化学、生物",
        "历史、地理、政治等",
        "适合常规班级成绩分析",
    ], GREEN)
    card(slide, 3.98, 1.54, 2.9, 3.65, "大学课程", [
        "高等数学、线性代数",
        "概率论与数理统计",
        "程序设计基础、大学英语",
        "按 CSV 表头动态识别",
    ], BLUE)
    card(slide, 7.20, 1.54, 2.9, 3.65, "过程性成绩", [
        "平时分、作业分",
        "期中考、期末考",
        "支持权重合成",
        "适合课程综合评价",
    ], AMBER)
    card(slide, 10.42, 1.54, 2.15, 3.65, "用户选择", [
        "选择课程",
        "选择维度",
        "选择图表",
        "选择导出内容",
    ], RED)
    notes(slide, """
这页说明项目不是只能分析语文数学。
我加了大学课程和过程性成绩样例，比如高等数学、线性代数、概率论，还有平时分、期中、期末等。
这能体现系统的通用性。
""")


def charts():
    slide = slide_base(7, "图表与对比分析：让结果更直观", "同一份数据可以从课程、班级、学生、风险等级等角度切换展示。")
    card(slide, 0.75, 1.48, 2.65, 1.28, "基础图表", ["柱状图、条形图", "折线图、面积图"], GREEN)
    card(slide, 3.60, 1.48, 2.65, 1.28, "结构图表", ["饼图、环形图", "堆叠图"], BLUE)
    card(slide, 6.45, 1.48, 2.65, 1.28, "诊断图表", ["热力图、箱线图", "雷达/能力条"], AMBER)
    card(slide, 9.30, 1.48, 2.65, 1.28, "对比方式", ["班级、课程、学生", "历史记录对比"], RED)
    bullet_box(slide, [
        "可演示维度：课程均分、班级质量、班级风险、课程优秀率、重点学生、头尾差距。",
        "可解释规则：60 分及格线、75 分关注线、85 分优秀线、25 分偏科阈值。",
        "展示目标：让台下同学不用看复杂表格，也能快速理解数据差异。",
    ], 0.95, 3.22, 11.3, 1.70, 15.5)
    for i, label in enumerate(["一键生成图表", "一键对比分析", "按维度筛选", "按内容导出"]):
        pill(slide, label, 1.0 + i * 2.95, 5.55, 2.35, [GREEN, BLUE, AMBER, RED][i])
    notes(slide, """
这里讲图表，不要只是念图表名称。
可以说：柱状图适合看均分，折线图适合看趋势，饼图适合看结构，热力图适合看班级和课程交叉差异。
这样听起来更像真正理解了图表用途。
""")


def diagnostics():
    slide = slide_base(8, "诊断与分层：从发现问题到安排任务", "系统不仅分析班级、课程和学生，还会自动生成三层作业和 7 天干预计划。")
    card(slide, 0.82, 1.55, 3.55, 4.25, "班级诊断", [
        "班级综合排名",
        "班级短板课程",
        "班级第一名",
        "风险学生数",
        "全科及格率",
        "班级管理建议",
    ], GREEN)
    card(slide, 4.88, 1.55, 3.55, 4.25, "课程诊断", [
        "每科均分",
        "及格率和优秀率",
        "最高分与最低分",
        "薄弱学生名单",
        "课程教学建议",
        "适合分层练习",
    ], BLUE)
    card(slide, 8.94, 1.55, 3.15, 4.25, "学生画像与分层", [
        "个人总分与排名",
        "风险等级",
        "优势课程",
        "薄弱课程",
        "基础/巩固/拓展三层",
        "差异化作业与 7 天计划",
    ], AMBER)
    notes(slide, """
这一页讲三层诊断。
班级层面看管理和整体差异，课程层面看教学短板，学生层面看个人情况。
新增分层教学后，系统还能把结论转化为三层作业和 7 天干预计划，形成“分析到行动”的闭环。
""")


def risk_report():
    slide = slide_base(9, "预警中心与报告中心", "系统把重点关注对象和分析结论整理出来，便于演示、保存和复盘。")
    card(slide, 0.82, 1.55, 3.55, 4.25, "预警中心", [
        "高风险 / 中风险 / 低风险分组",
        "支持按班级筛选",
        "显示风险原因和重点课程",
        "给出下一次目标分",
        "建议后续跟进方式",
    ], RED)
    card(slide, 4.88, 1.55, 3.55, 4.25, "报告中心", [
        "页面内预览分析报告",
        "可选择报告模板",
        "导出 Markdown 文件",
        "支持姓名、学号隐私脱敏",
        "包含项目背景、数据概况、班级分析、课程分析、重点学生和后续计划",
    ], BLUE)
    card(slide, 8.94, 1.55, 3.15, 4.25, "历史记录", [
        "保存多次分析结果",
        "比较不同数据集",
        "支持回看历史摘要",
        "适合演示“多次分析”",
    ], GREEN)
    notes(slide, """
这一页可以承接前面的诊断结果。
预警不是给学生贴标签，而是帮助快速定位需要重点关注的数据点。
报告中心的作用是把前面的图表和结论整理成材料，便于课程提交和展示；公开分享时可以开启隐私保护导出。
""")


def doc_qa():
    slide = slide_base(10, "扩展功能：文档问答与引用来源", "补充轻量级文档问答模块，展示“文档上传、文本切分、检索问答、引用来源”的基本流程。")
    card(slide, 0.82, 1.55, 3.55, 4.25, "文档上传", [
        "支持 txt / md / csv",
        "也可以直接粘贴文本",
        "支持多文件管理",
        "支持清空和删除",
    ], GREEN)
    card(slide, 4.88, 1.55, 3.55, 4.25, "文本切分与问答", [
        "上传后切分为文本片段",
        "根据问题检索相关片段",
        "返回简要回答",
        "显示引用来源",
    ], BLUE)
    card(slide, 8.94, 1.55, 3.15, 4.25, "边界说明", [
        "当前是本地检索式问答",
        "不依赖网络和 API key",
        "适合现场稳定演示",
        "后续可接入大模型 API",
    ], AMBER)
    notes(slide, """
这里一定要说清楚边界。
它不是完整的大模型系统，而是本地检索式问答，用来展示知识库问答的基本流程。
这样说比较稳，也更符合当前项目实际。
""")


def ui_config():
    slide = slide_base(11, "易用性设计：让用户自己选择", "系统提供更多可调整选项，让不熟悉代码的人也能按照页面提示完成分析。")
    card(slide, 0.75, 1.52, 2.75, 3.80, "数据选择", [
        "上传自己的 CSV",
        "切换演示样例",
        "选择人数和班级规模",
        "查看当前数据集摘要",
    ], GREEN)
    card(slide, 3.75, 1.52, 2.75, 3.80, "分析选择", [
        "选择课程数量和课程名称",
        "选择计分项目",
        "设置各项成绩权重",
        "选择对比维度",
    ], BLUE)
    card(slide, 6.75, 1.52, 2.75, 3.80, "呈现选择", [
        "切换图表类型",
        "切换布局密度",
        "切换主题颜色",
        "选择导出内容",
    ], AMBER)
    card(slide, 9.75, 1.52, 2.75, 3.80, "帮助引导", [
        "页面内 Help 说明",
        "演示模式提示顺序",
        "错误提示说明原因",
        "测试指南写明步骤",
    ], RED)
    notes(slide, """
这页回应“操作要简单，但是功能要丰富”。
我的设计思路是把复杂功能拆成可选择项：用户不需要改代码，只需要在页面上选择课程、维度、图表和导出内容。
""")


def architecture():
    slide = slide_base(12, "技术实现：零第三方运行依赖", "运行时只依赖 Python 标准库和浏览器，降低现场展示和课程检查时的环境风险。")
    steps = [
        ("CSV / 文档", 0.80, GREEN),
        ("数据校验", 2.85, BLUE),
        ("统计计算", 4.90, AMBER),
        ("规则诊断", 6.95, RED),
        ("Canvas 图表", 9.00, BLUE),
        ("报告导出", 11.05, GREEN),
    ]
    for label, x, color in steps:
        card(slide, x, 1.64, 1.55, 1.05, label, [""], color)
    for x in [2.45, 4.50, 6.55, 8.60, 10.65]:
        line = slide.shapes.add_connector(1, Inches(x), Inches(2.16), Inches(x + 0.30), Inches(2.16))
        line.line.color.rgb = RGBColor(150, 166, 178)
        line.line.width = Pt(1.4)
    card(slide, 0.90, 3.46, 3.35, 1.68, "后端", ["http.server 提供本地服务", "csv / statistics / json 完成分析", "接口保持 /api/analyze 兼容"], GREEN)
    card(slide, 4.95, 3.46, 3.35, 1.68, "前端", ["HTML + CSS + JavaScript", "Canvas 绘制图表", "localStorage 保存历史记录"], BLUE)
    card(slide, 9.00, 3.46, 3.35, 1.68, "稳定性", ["不要求安装 Flask 或图表库", "上传不同数据后实时计算", "错误样例返回明确提示"], AMBER)
    notes(slide, """
技术实现这里要讲得简洁。
不是说第三方库不好，而是本课程展示时环境稳定很重要。
所以项目运行保持零第三方依赖，老师检查时只要有 Python 和浏览器就能跑。
""")


def demo_route():
    slide = slide_base(13, "现场演示路线", "课程安排为 5 分钟讲解 + 3 分钟演示与问答，演示只走最能证明项目有效的主线。")
    bullet_box(slide, [
        "1. 打开首页：说明项目定位，展示当前数据集摘要。",
        "2. 一键生成图表：切换柱状图、折线图、饼图、热力图、箱线图等。",
        "3. 一键对比分析：展示班级对比、课程对比、学生对比和历史对比。",
        "4. 上传大学课程样例：展示高等数学、线性代数、概率论等课程。",
        "5. 上传过程性成绩样例：展示平时分、作业分、期中、期末按权重合成。",
        "6. 打开预警中心和学生画像：说明风险等级、优势课程和薄弱课程。",
        "7. 打开文档问答：上传说明文本，提问并查看引用来源。",
        "8. 打开报告中心：预览报告并导出 Markdown。",
    ], 0.95, 1.52, 11.6, 4.80, 15)
    notes(slide, """
这一页是演示素材总览，真正上台时只选其中四步，控制在约 2 分 30 秒，预留约 30 秒问答。
重点是先证明系统能打开，再证明不同数据会重新计算，最后展示诊断或隐私报告导出。
文档问答属于备用创新点，时间紧时不演示。
""")


def testing():
    slide = slide_base(14, "测试样例与异常处理", "准备正常样例和错误样例，用来证明系统不是只能运行默认数据。")
    card(slide, 0.75, 1.52, 3.70, 4.35, "正常样例", [
        "balanced_demo.csv：均衡数据",
        "risk_heavy.csv：风险学生较多",
        "class_gap.csv：班级差距明显",
        "excellent_demo.csv：优秀率较高",
        "university_courses.csv：大学课程",
        "university_components.csv：过程性成绩",
    ], GREEN)
    card(slide, 4.85, 1.52, 3.70, 4.35, "错误样例", [
        "invalid_missing_column.csv",
        "invalid_score_range.csv",
        "invalid_non_numeric.csv",
        "预期：页面提示错误，不生成错误结果",
    ], RED)
    card(slide, 8.95, 1.52, 3.25, 4.35, "自动化检查", [
        "python -m unittest discover -s tests",
        "node --check static\\app.js",
        "python -m py_compile app.py tests\\test_app.py",
        "通过时显示 OK 或无报错",
    ], BLUE)
    notes(slide, """
如果老师问怎么测试，可以按这一页回答。
正常样例用于证明不同场景能分析，错误样例用于证明异常处理。
自动化命令用于检查后端接口、前端 JS 语法和 Python 语法。
""")


def highlights():
    slide = slide_base(15, "加分点设计：实用性、创新性、现场表现", "围绕课程评分中的加分项，项目专门设计了可展示、可解释、可验证的功能。")
    card(slide, 0.82, 1.55, 3.55, 3.90, "实用性", [
        "真实 CSV 上传与错误校验",
        "多班级、多课程、过程性成绩分析",
        "学生画像、预警名单和教学建议",
        "隐私脱敏报告可安全分享",
    ], GREEN)
    card(slide, 4.88, 1.55, 3.55, 3.90, "创新性", [
        "智能洞察实验室",
        "数据健康度和 AI 风格简报",
        "异常洞察与提分目标模拟",
        "三层作业与 7 天干预计划",
    ], BLUE)
    card(slide, 8.94, 1.55, 3.15, 3.90, "现场表现", [
        "一键演示路线",
        "内置多组测试样例",
        "1000/10000 人压力数据",
        "上传不同 CSV 即时变化",
        "PPT、备注和 Word 稿齐全",
    ], AMBER)
    notes(slide, """
这一页直接对应课程 PPT 的加分项。
讲的时候可以说：实用性体现在真实成绩表可以分析并隐私导出；创新性体现在智能洞察、提分模拟、三层作业和 7 天干预；现场表现体现在一键演示、样例数据和压力数据都准备好了。
注意表达要稳，不要说成真正的大模型，而是“AI 风格的可解释规则简报”。
""")


def defense():
    slide = slide_base(16, "答辩问题准备", "提前准备几个老师可能追问的问题，回答时保持简洁、诚实、可验证。")
    bullet_box(slide, [
        "为什么不使用 Flask？为了保持零第三方运行依赖，降低现场安装和环境问题。",
        "为什么不用机器学习？教学场景更需要规则清楚、结果可解释；后续可以扩展预测模型。",
        "如何证明不是静态页面？现场上传不同 CSV，指标、图表、风险名单都会重新计算。",
        "CSV 用 Excel 打开乱码怎么办？样例和导出文件使用 UTF-8 with BOM，兼容 Excel 打开。",
        "文档问答是不是大模型？当前是本地检索式问答，展示流程；正式版可以接入大模型 API。",
        "后续如何扩展？可以加入数据库、多用户、权限管理、云部署、PDF 报告和历史趋势。",
    ], 0.95, 1.52, 11.6, 4.80, 15.5)
    notes(slide, """
答辩时要诚实说明项目边界。
比如文档问答目前是本地检索，不要夸大成完整大模型系统。
如果被问到为什么不用框架，就回答课程展示更重视可运行和稳定，所以选择标准库实现。
""")


def summary():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, RGBColor(236, 244, 246))
    textbox(slide, "总结", 0.85, 0.75, 2.5, 0.55, 30, NAVY, True)
    textbox(slide, "EduInsight 将原始成绩数据转化为可理解、可对比、可导出的学情分析结果。", 0.88, 1.45, 10.8, 0.45, 20, INK, True)
    card(slide, 0.9, 2.45, 3.4, 2.2, "符合课程要求", ["源码可运行", "PPT 和文档完整", "围绕 Who / Why / What / How 展示"], GREEN)
    card(slide, 4.9, 2.45, 3.4, 2.2, "体现程序设计实践", ["CSV 解析与校验", "统计计算和规则诊断", "前端交互与图表绘制"], BLUE)
    card(slide, 8.9, 2.45, 3.4, 2.2, "适合课堂演示", ["功能丰富", "样例充足", "路线清晰", "便于老师和同学理解"], AMBER)
    textbox(slide, "谢谢老师和同学们！", 0.9, 5.75, 4.8, 0.5, 24, NAVY, True)
    footer(slide, 17)
    notes(slide, """
结尾要简短。
可以说：以上就是我的项目介绍，接下来我会打开系统做现场演示，或者请老师和同学提问。
""")


for builder in [
    cover,
    requirements,
    why,
    overview,
    workflow,
    customization,
    charts,
    diagnostics,
    risk_report,
    doc_qa,
    ui_config,
    architecture,
    demo_route,
    testing,
    highlights,
    defense,
    summary,
]:
    builder()

prs.save(OUT)
print(OUT)
