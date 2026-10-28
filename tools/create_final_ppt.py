from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt


OUT = Path(__file__).resolve().parents[1] / "docs" / "EduInsight_学情诊断工作台_最终演示PPT.pptx"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

BG = RGBColor(244, 247, 248)
DARK = RGBColor(31, 79, 95)
BLUE = RGBColor(52, 103, 214)
GREEN = RGBColor(33, 128, 106)
AMBER = RGBColor(179, 107, 0)
RED = RGBColor(180, 59, 59)
TEXT = RGBColor(23, 33, 43)
MUTED = RGBColor(96, 112, 128)
WHITE = RGBColor(255, 255, 255)
LINE = RGBColor(216, 224, 232)
FONT = "Microsoft YaHei"


def set_bg(slide, color=BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_text(slide, text, x, y, w, h, size=18, color=TEXT, bold=False):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = FONT
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    return box


def add_title(slide, title, subtitle=""):
    add_text(slide, title, 0.65, 0.35, 9.5, 0.55, 25, DARK, True)
    if subtitle:
        add_text(slide, subtitle, 0.68, 0.92, 10.5, 0.35, 11, MUTED)
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.25), Inches(1.0), Inches(0.05))
    line.fill.solid()
    line.fill.fore_color.rgb = GREEN
    line.line.fill.background()


def add_footer(slide, idx):
    add_text(slide, f"EduInsight 学情诊断工作台  |  程序设计实践  |  {idx:02d}", 8.8, 7.08, 3.8, 0.25, 8.5, MUTED)


def add_card(slide, x, y, w, h, title, body, accent=BLUE):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = WHITE
    shape.line.color.rgb = LINE
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.08), Inches(h))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()
    add_text(slide, title, x + 0.18, y + 0.13, w - 0.35, 0.35, 14.5, TEXT, True)
    tb = slide.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.52), Inches(w - 0.35), Inches(h - 0.62))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(body):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = FONT
        p.font.size = Pt(10.5)
        p.font.color.rgb = MUTED
        p.space_after = Pt(4)


def add_bullets(slide, items, x, y, w, h, size=15):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.clear()
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.name = FONT
        p.font.size = Pt(size)
        p.font.color.rgb = TEXT
        p.space_after = Pt(7)


def slide_cover():
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide, RGBColor(238, 243, 246))
    band = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.0))
    band.fill.solid()
    band.fill.fore_color.rgb = DARK
    band.line.fill.background()
    add_text(slide, "EduInsight 学情诊断工作台", 0.78, 1.55, 8.0, 0.75, 36, DARK, True)
    add_text(slide, "学生成绩分析 · 学情预警 · 多图表对比 · 报告导出", 0.83, 2.34, 8.6, 0.35, 17, MUTED)
    add_card(slide, 0.85, 3.15, 2.65, 1.35, "Who", ["教师、班主任、教学管理人员"], GREEN)
    add_card(slide, 3.78, 3.15, 2.65, 1.35, "Why", ["把成绩表转化为可行动的教学诊断"], BLUE)
    add_card(slide, 6.71, 3.15, 2.65, 1.35, "What", ["导入、统计、诊断、画像、预警、报告"], AMBER)
    add_card(slide, 9.64, 3.15, 2.65, 1.35, "How", ["Python 标准库 + 原生前端 + Canvas"], RED)
    add_text(slide, "零第三方依赖：python app.py 即可运行", 0.85, 5.35, 7.0, 0.38, 16, TEXT, True)
    add_text(slide, "课程项目演示 PPT", 0.85, 5.85, 4.2, 0.3, 12, MUTED)
    add_footer(slide, 1)


def add_regular_slide(idx, title, subtitle, cards=None, bullets=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(slide)
    add_title(slide, title, subtitle)
    if cards:
        for card in cards:
            add_card(slide, *card)
    if bullets:
        add_bullets(slide, bullets, 0.9, 1.55 if not cards else 5.3, 11.8, 1.4 if cards else 5.2, 15)
    add_footer(slide, idx)


slide_cover()

add_regular_slide(
    2,
    "课程要求与项目对应",
    "源码可执行、PPT 必须有、资料完整，路演说明 Who / Why / What / How",
    [
        (0.75, 1.65, 2.85, 1.5, "源码可执行", ["run_demo.bat", "python app.py", "浏览器打开 127.0.0.1:5000"], GREEN),
        (3.9, 1.65, 2.85, 1.5, "功能完整", ["导入 → 分析 → 诊断 → 预警 → 报告", "支持大学课程与过程性成绩"], BLUE),
        (7.05, 1.65, 2.85, 1.5, "资料完整", ["README、PPT、讲稿、报告草稿", "测试指南、答辩 Q&A、样例数据"], AMBER),
        (10.2, 1.65, 2.35, 1.5, "加分点", ["实用性、创新性", "现场表现"], RED),
    ],
    ["选题来源：课程推荐的数据分析方向“中小学单科或者多科成绩分析”。", "扩展方向：中小学科目 + 高等数学、线性代数、概率论与数理统计等大学课程。"],
)

add_regular_slide(
    3,
    "项目背景：成绩表不等于教学诊断",
    "教师真正需要的是从数据到行动建议",
    [
        (0.8, 1.65, 3.7, 3.6, "传统方式痛点", ["手工统计均分、及格率", "手工排序和筛选风险学生", "班级、科目、学生之间难以快速对比", "分析结果难以直接形成报告"], RED),
        (4.85, 1.65, 3.7, 3.6, "系统目标", ["读取 CSV 成绩数据", "自动生成图表和诊断", "定位薄弱科目和重点学生", "输出可提交的分析报告"], GREEN),
        (8.9, 1.65, 3.25, 3.6, "价值", ["减少重复劳动", "提高分析效率", "结论可解释", "方便课堂展示和后续扩展"], BLUE),
    ],
)

add_regular_slide(
    4,
    "系统流程与架构",
    "数据导入 → 统计分析 → 风险诊断 → 可视化 → 报告导出",
    [
        (0.85, 1.65, 2.55, 1.35, "CSV 导入", ["上传文件或选择样例"], GREEN),
        (3.65, 1.65, 2.55, 1.35, "数据校验", ["列名、数字、范围、分项"], BLUE),
        (6.45, 1.65, 2.55, 1.35, "统计诊断", ["均分、排名、风险、建议"], AMBER),
        (9.25, 1.65, 2.55, 1.35, "图表报告", ["Canvas 图表、Markdown 报告"], RED),
        (0.9, 3.75, 3.5, 1.6, "后端", ["Python 标准库", "http.server / csv / statistics / json"], GREEN),
        (4.9, 3.75, 3.5, 1.6, "前端", ["HTML + CSS + JavaScript", "Canvas 绘制多种图表"], BLUE),
        (8.9, 3.75, 3.5, 1.6, "数据", ["CSV 样例、错误样例", "历史记录保存在 localStorage"], AMBER),
    ],
)

add_regular_slide(
    5,
    "核心功能模块",
    "从班级到科目，再到具体学生",
    [
        (0.75, 1.55, 3.55, 1.55, "总览中心", ["人数、班级数、科目数、均分、风险人数"], GREEN),
        (4.9, 1.55, 3.55, 1.55, "图表中心", ["多图表、多维度、一键切换对比"], BLUE),
        (9.05, 1.55, 3.55, 1.55, "班级诊断", ["排名、短板、优势、风险、建议"], AMBER),
        (0.75, 3.65, 3.55, 1.55, "科目诊断", ["均分、及格率、优秀率、薄弱名单"], RED),
        (4.9, 3.65, 3.55, 1.55, "学生画像", ["排名、优势、薄弱、能力条、建议"], BLUE),
        (9.05, 3.65, 3.55, 1.55, "报告中心", ["Markdown、CSV、复制、打印"], GREEN),
    ],
)

add_regular_slide(
    6,
    "多图表对比分析",
    "不只是一个柱状图，而是一个可切换的图表中心",
    [
        (0.8, 1.55, 3.55, 4.6, "图表类型", ["柱状图、条形图、折线图、面积图", "饼图、环形图、雷达图", "分组柱状、堆叠柱状、热力图", "散点图、气泡图、仪表盘", "箱线图、瀑布图、棒棒糖图"], BLUE),
        (4.75, 1.55, 3.55, 4.6, "分析维度", ["科目均分、及格率、优秀率", "科目极差、箱线分布、偏离", "班级均分、班级质量、班级风险", "班级-科目热力图、班级气泡", "分数分布、头尾学生、总体仪表"], GREEN),
        (8.7, 1.55, 3.55, 4.6, "演示讲法", ["先选维度，再换图表", "用热力图讲班级短板", "用箱线图讲离散程度", "用气泡图讲均分、及格率、风险人数", "用仪表盘讲总体水平"], AMBER),
    ],
)

add_regular_slide(
    7,
    "数据适应性：不局限于语文数学",
    "动态科目、大学课程、过程性成绩、自定义权重",
    [
        (0.8, 1.55, 3.55, 3.8, "普通总评成绩", ["学号, 姓名, 班级, 语文, 数学, 英语", "也可以替换为任意课程名称"], GREEN),
        (4.75, 1.55, 3.55, 3.8, "大学课程", ["高等数学", "线性代数", "概率论与数理统计", "大学英语、程序设计基础"], BLUE),
        (8.7, 1.55, 3.55, 3.8, "过程性成绩", ["课程-平时分", "课程-作业分", "课程-期中考", "课程-期末考", "用户可调整权重"], AMBER),
    ],
)

add_regular_slide(
    8,
    "核心规则：可解释的学情预警",
    "规则清楚，方便教师理解和现场答辩",
    [
        (0.8, 1.55, 2.7, 1.35, "60 分", ["及格线"], GREEN),
        (3.75, 1.55, 2.7, 1.35, "75 分", ["关注线，低于该分进入薄弱科目"], BLUE),
        (6.7, 1.55, 2.7, 1.35, "85 分", ["优秀线，识别优势科目"], AMBER),
        (9.65, 1.55, 2.7, 1.35, "25 分", ["偏科阈值"], RED),
    ],
    ["高风险：均分较低或薄弱科目较多。", "中风险：存在薄弱科目、均分低于关注线或偏科明显。", "规则可在页面调整，避免固定死板。"],
)

add_regular_slide(
    9,
    "大规模与自主配置",
    "给用户更多选择空间，同时保持演示稳定",
    [
        (0.8, 1.55, 3.55, 3.7, "大规模数据", ["支持生成 1000 人、10000 人演示数据", "后端全量统计", "前端关键记录展示，避免卡顿"], GREEN),
        (4.75, 1.55, 3.55, 3.7, "用户自定义", ["人数、班级数", "课程名称和数量", "记分项目和权重", "风险规则和导出内容"], BLUE),
        (8.7, 1.55, 3.55, 3.7, "界面自定义", ["页面宽度、密度、颜色", "图表高度、模块显示隐藏", "简体中文 / English / 繁体中文"], AMBER),
    ],
)

add_regular_slide(
    10,
    "测试样例与异常处理",
    "正常数据、错误数据、大规模数据都可演示",
    [
        (0.75, 1.55, 3.7, 4.25, "正常样例", ["balanced_demo.csv", "risk_heavy.csv", "class_gap.csv", "excellent_demo.csv", "university_courses.csv", "university_components.csv"], GREEN),
        (4.85, 1.55, 3.7, 4.25, "错误样例", ["invalid_missing_column.csv", "invalid_score_range.csv", "invalid_non_numeric.csv", "预期：弹出错误提示，不继续分析"], RED),
        (8.95, 1.55, 3.25, 4.25, "自动化测试", ["python -m unittest discover -s tests", "node --check static\\app.js", "python -m py_compile app.py tests\\test_app.py"], BLUE),
    ],
)

add_regular_slide(
    11,
    "现场演示路线",
    "5 分钟讲解后，用 3 分钟快速证明项目可运行",
    bullets=[
        "1. 打开首页：展示总览指标和项目定位。",
        "2. 图表中心：切换科目质量、班科热力、气泡图、箱线图。",
        "3. 风险样例：展示预警中心和重点帮扶名单。",
        "4. 大学课程：展示高等数学、线性代数、概率论与数理统计。",
        "5. 过程性成绩：展示平时分、作业分、期中考、期末考权重合成。",
        "6. 学生画像：展示个人优势、薄弱科目和建议。",
        "7. 报告中心：导出 Markdown 或 CSV。",
        "8. 错误样例：上传 invalid_score_range.csv，展示数据校验。",
    ],
)

add_regular_slide(
    12,
    "项目亮点与创新性",
    "实用、完整、可解释、可扩展",
    [
        (0.8, 1.55, 3.55, 3.8, "实用性", ["解决教师真实成绩分析问题", "从数据到教学建议"], GREEN),
        (4.75, 1.55, 3.55, 3.8, "完整性", ["导入、统计、诊断、预警、画像、历史、报告", "不是静态页面"], BLUE),
        (8.7, 1.55, 3.55, 3.8, "创新性", ["大学课程与过程性成绩", "多图表、多维度、自定义界面", "大规模数据演示"], AMBER),
    ],
)

add_regular_slide(
    13,
    "答辩问题准备",
    "老师可能会问的问题",
    bullets=[
        "为什么不用 Flask？为了零依赖，降低现场运行风险。",
        "为什么不用机器学习？本项目强调可解释规则，教师更容易理解。",
        "怎么证明不是静态页面？现场上传不同 CSV，所有指标和图表都会重新计算。",
        "怎么处理大数据？后端全量统计，前端只展示关键记录。",
        "CSV 打开乱码怎么办？样例和导出 CSV 都使用 UTF-8 with BOM。",
        "后续怎么扩展？SQLite 历史库、PDF 报告、趋势图、分层作业、账号权限。",
    ],
)

slide = prs.slides.add_slide(prs.slide_layouts[6])
set_bg(slide, RGBColor(238, 243, 246))
add_text(slide, "总结", 0.85, 0.75, 2.5, 0.55, 30, DARK, True)
add_text(slide, "EduInsight 把原始成绩表转化为可解释、可展示、可导出的教学诊断结果。", 0.88, 1.45, 10.5, 0.45, 20, TEXT, True)
add_card(slide, 0.9, 2.45, 3.4, 2.2, "符合课程要求", ["源码可运行", "PPT 和文档完整", "讲解围绕 Who / Why / What / How"], GREEN)
add_card(slide, 4.9, 2.45, 3.4, 2.2, "体现实践能力", ["CSV 解析与校验", "统计计算与规则诊断", "前端交互与 Canvas 绘图"], BLUE)
add_card(slide, 8.9, 2.45, 3.4, 2.2, "具备展示价值", ["功能丰富", "测试样例充足", "演示路线清晰"], AMBER)
add_text(slide, "谢谢老师！", 0.9, 5.75, 4.5, 0.5, 24, DARK, True)
add_footer(slide, 14)

prs.save(OUT)
print(OUT)
