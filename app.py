from __future__ import annotations

import csv
import io
import json
import mimetypes
import random
from dataclasses import dataclass
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from statistics import mean, median
from urllib.parse import parse_qs, unquote, urlparse


BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "sample_scores.csv"
EXAMPLE_DIR = BASE_DIR / "data" / "examples"
TEMPLATE_FILE = BASE_DIR / "templates" / "index.html"
PAGE_ROUTES = {
    "/": ("overview", "总览", "查看当前数据状态，并从常用入口开始分析。"),
    "/index.html": ("overview", "总览", "查看当前数据状态，并从常用入口开始分析。"),
    "/charts": ("charts", "图表分析", "选择图表类型和分析维度，直观比较课程、班级与学生表现。"),
    "/diagnostics": ("diagnostics", "班级与科目诊断", "从智能洞察、班级和科目三个层面定位主要问题。"),
    "/students": ("students", "学生与预警", "查看学生画像、风险原因、分层任务和干预计划。"),
    "/history": ("history", "历史对比", "保存多次分析快照，并比较考试前后的关键变化。"),
    "/documents": ("documents", "文档问答", "管理多个文档，完成文本切分、检索问答和来源引用。"),
    "/reports": ("reports", "报告中心", "预览、复制、打印或导出不同用途的分析报告。"),
    "/settings": ("settings", "设置与帮助", "配置数据、课程、记分权重、分析规则和界面外观。"),
    "/about": ("about", "项目说明", "了解项目定位、技术架构、课程要求与答辩要点。"),
}
SUBJECTS = ["语文", "数学", "英语", "物理", "化学"]
ID_COLUMNS = ["学号", "姓名", "班级"]
COMPONENT_WEIGHTS = {"平时分": 0.2, "作业分": 0.2, "期中考": 0.2, "期末考": 0.4}
COMPONENT_ALIASES = {
    "平时": "平时分",
    "平时分": "平时分",
    "平时成绩": "平时分",
    "课堂表现": "平时分",
    "作业": "作业分",
    "作业分": "作业分",
    "作业成绩": "作业分",
    "期中": "期中考",
    "期中考": "期中考",
    "期中考试": "期中考",
    "期中成绩": "期中考",
    "期末": "期末考",
    "期末考": "期末考",
    "期末考试": "期末考",
    "期末成绩": "期末考",
}
MAX_COMPONENTS = 8
PASS_LINE = 60
EXCELLENT_LINE = 85
WATCH_LINE = 75
DEFAULT_RULES = {
    "passLine": PASS_LINE,
    "watchLine": WATCH_LINE,
    "excellentLine": EXCELLENT_LINE,
    "highRiskAverage": 65,
    "imbalanceLine": 25,
}
HOST = "127.0.0.1"
PORT = 5000
MAX_RETURNED_STUDENTS = 500
MAX_RETURNED_PROFILES = 500
MAX_RETURNED_RISKS = 500
EXAMPLE_DATASETS = {
    "balanced": {"file": "balanced_demo.csv", "name": "均衡演示数据"},
    "risk": {"file": "risk_heavy.csv", "name": "风险学生较多"},
    "class_gap": {"file": "class_gap.csv", "name": "班级差距明显"},
    "excellent": {"file": "excellent_demo.csv", "name": "整体优秀数据"},
    "edge": {"file": "small_edge.csv", "name": "边界分数数据"},
    "partial": {"file": "partial_subject_weak.csv", "name": "单科薄弱数据"},
    "polarized": {"file": "polarized_scores.csv", "name": "两极分化数据"},
    "single_class": {"file": "single_class.csv", "name": "单班级数据"},
    "many_classes": {"file": "many_classes.csv", "name": "多班级数据"},
    "low_pass": {"file": "low_pass_rate.csv", "name": "及格率偏低数据"},
    "university": {"file": "university_courses.csv", "name": "大学课程总评数据"},
    "university_components": {"file": "university_components.csv", "name": "大学过程性成绩数据"},
}
CUSTOM_PROFILES = {"balanced", "risk", "excellent", "gap", "partial", "polarized", "university"}
CUSTOM_COMPONENT_MODES = {"final", "component"}


@dataclass
class Student:
    student_id: str
    name: str
    class_name: str
    scores: dict[str, float]
    components: dict[str, dict[str, float]] | None = None

    @property
    def total(self) -> float:
        return sum(self.scores.values())

    @property
    def average(self) -> float:
        return self.total / len(self.scores)


def parse_score_csv(raw_text: str, component_weights: dict[str, float] | None = None) -> list[Student]:
    component_weights = normalize_component_weights(component_weights)
    stream = io.StringIO(raw_text.strip().lstrip("\ufeff"))
    reader = csv.DictReader(stream)
    reader.fieldnames = [field.strip() for field in (reader.fieldnames or [])]
    missing = set(ID_COLUMNS) - set(reader.fieldnames or [])
    if missing:
        raise ValueError(f"CSV 缺少列：{', '.join(sorted(missing))}")

    subjects, component_columns, direct_columns = detect_score_columns(reader.fieldnames or [], component_weights)
    if not subjects:
        raise ValueError("CSV 至少需要包含一个科目成绩列")

    students: list[Student] = []
    for line_no, row in enumerate(reader, start=2):
        if not any((value or "").strip() for value in row.values()):
            continue
        scores: dict[str, float] = {}
        components: dict[str, dict[str, float]] = {}
        for subject in subjects:
            if subject in component_columns:
                subject_components = {}
                for component, column in component_columns[subject].items():
                    subject_components[component] = parse_score_value(row.get(column), line_no, f"{subject}-{component}")
                scores[subject] = round(
                    sum(subject_components[component] * component_weights[component] for component in component_weights),
                    1,
                )
                components[subject] = subject_components
            else:
                column = direct_columns[subject]
                scores[subject] = parse_score_value(row.get(column), line_no, subject)

        students.append(
            Student(
                student_id=row["学号"].strip(),
                name=row["姓名"].strip(),
                class_name=row["班级"].strip(),
                scores=scores,
                components=components or None,
            )
        )

    if not students:
        raise ValueError("CSV 中没有有效学生数据")
    return students


def normalize_component_weights(component_weights: dict[str, float] | None = None) -> dict[str, float]:
    raw_weights = component_weights or COMPONENT_WEIGHTS
    cleaned: dict[str, float] = {}
    for name, weight in raw_weights.items():
        component = str(name).strip()
        if not component:
            continue
        value = float(weight)
        if value > 1:
            value = value / 100
        if value < 0:
            raise ValueError("记分项目占比不能为负数")
        cleaned[component] = value

    if not cleaned:
        raise ValueError("至少需要设置一个记分项目")
    if len(cleaned) > MAX_COMPONENTS:
        raise ValueError(f"记分项目最多支持 {MAX_COMPONENTS} 个")

    total = sum(cleaned.values())
    if total <= 0:
        raise ValueError("记分项目占比总和必须大于 0")
    if abs(total - 1) > 0.001:
        raise ValueError("记分项目占比总和必须等于 100%")
    return cleaned


def detect_score_columns(
    fieldnames: list[str], component_weights: dict[str, float] | None = None
) -> tuple[list[str], dict[str, dict[str, str]], dict[str, str]]:
    component_weights = normalize_component_weights(component_weights)
    score_columns = [field for field in fieldnames if field not in ID_COLUMNS and field]
    direct_columns: dict[str, str] = {}
    component_columns: dict[str, dict[str, str]] = {}
    ordered_subjects: list[str] = []

    for column in score_columns:
        component_info = parse_component_column(column, component_weights)
        if component_info:
            subject, component = component_info
            if subject not in ordered_subjects:
                ordered_subjects.append(subject)
            component_columns.setdefault(subject, {})[component] = column
        else:
            if column not in ordered_subjects:
                ordered_subjects.append(column)
            direct_columns[column] = column

    default_columns = set(SUBJECTS)
    if set(score_columns).issubset(default_columns) and set(score_columns) != default_columns:
        missing = default_columns - set(score_columns)
        raise ValueError(f"CSV 缺少列：{', '.join(sorted(missing))}")

    duplicate_subjects = set(direct_columns) & set(component_columns)
    if duplicate_subjects:
        raise ValueError(f"CSV 中科目同时出现总评列和分项列：{', '.join(sorted(duplicate_subjects))}")

    for subject, columns in component_columns.items():
        missing_components = set(component_weights) - set(columns)
        if missing_components:
            raise ValueError(
                f"CSV 缺少 {subject} 的分项列：{', '.join(sorted(missing_components))}"
            )

    return ordered_subjects, component_columns, direct_columns


def parse_component_column(
    column: str, component_weights: dict[str, float] | None = None
) -> tuple[str, str] | None:
    component_weights = normalize_component_weights(component_weights)
    component_lookup = {
        normalize_component_name(component): component
        for component in component_weights
    }
    for separator in ("-", "_", "－", "—", ":", "："):
        if separator not in column:
            continue
        subject, raw_component = [part.strip() for part in column.rsplit(separator, 1)]
        normalized = normalize_component_name(raw_component)
        component = component_lookup.get(normalized) or COMPONENT_ALIASES.get(normalized)
        if subject and component:
            return subject, component
    return None


def normalize_component_name(name: str) -> str:
    return str(name).strip().replace(" ", "")


def parse_score_value(raw_value: str | None, line_no: int, label: str) -> float:
    try:
        score = float((raw_value or "").strip())
    except ValueError as exc:
        raise ValueError(f"第 {line_no} 行 {label} 存在非数字成绩") from exc
    if score < 0 or score > 100:
        raise ValueError(f"第 {line_no} 行 {label} 成绩超出 0-100 范围")
    return score


def parse_component_weights_from_payload(payload: dict) -> dict[str, float]:
    components = payload.get("components")
    if components is None:
        return COMPONENT_WEIGHTS
    return parse_component_weights(components)


def parse_rules_from_payload(payload: dict) -> dict[str, float]:
    return normalize_rules(payload.get("rules"))


def parse_component_weights_from_query(query: dict[str, list[str]]) -> dict[str, float]:
    raw_components = query.get("components", [""])[0]
    if not raw_components:
        return COMPONENT_WEIGHTS
    return parse_component_weights(raw_components)


def parse_rules_from_query(query: dict[str, list[str]]) -> dict[str, float]:
    rules = {}
    for key in DEFAULT_RULES:
        if key in query:
            rules[key] = query[key][0]
    return normalize_rules(rules)


def parse_component_weights(raw_components: object) -> dict[str, float]:
    if isinstance(raw_components, str):
        items = []
        for part in raw_components.replace("，", ",").split(","):
            if not part.strip():
                continue
            if ":" in part:
                name, weight = part.split(":", 1)
            elif "：" in part:
                name, weight = part.split("：", 1)
            else:
                raise ValueError("记分项目格式应为 项目:占比，例如 平时分:20")
            items.append({"name": name.strip(), "weight": weight.strip()})
        raw_components = items

    if not isinstance(raw_components, list):
        raise ValueError("记分项目必须是列表或 项目:占比 格式")

    weights = {}
    for item in raw_components:
        if not isinstance(item, dict):
            raise ValueError("记分项目必须包含名称和占比")
        name = str(item.get("name", "")).strip()
        raw_weight = item.get("weight", "")
        if not name:
            continue
        try:
            weight = float(raw_weight)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{name} 的占比必须是数字") from exc
        weights[name] = weight
    return normalize_component_weights(weights)


def parse_custom_generation_query(raw_query: str) -> dict:
    query = parse_qs(raw_query, keep_blank_values=True)
    try:
        size = int(query.get("size", ["200"])[0])
        class_count = int(query.get("classes", ["4"])[0])
    except ValueError as exc:
        raise ValueError("人数和班级数必须是整数") from exc

    if not 1 <= size <= 20000:
        raise ValueError("人数必须在 1-20000 之间")
    if not 1 <= class_count <= 200:
        raise ValueError("班级数必须在 1-200 之间")
    if class_count > size:
        raise ValueError("班级数不能超过学生人数")

    subject_text = query.get("subjects", [",".join(SUBJECTS)])[0]
    subjects = [subject.strip() for subject in subject_text.replace("，", ",").split(",") if subject.strip()]
    if not subjects:
        raise ValueError("至少需要设置一门课程")
    if len(subjects) > 20:
        raise ValueError("课程数量最多支持 20 门")
    if len(set(subjects)) != len(subjects):
        raise ValueError("课程名称不能重复")

    profile = query.get("profile", ["balanced"])[0]
    if profile not in CUSTOM_PROFILES:
        raise ValueError("不支持的数据类型")
    component_mode = query.get("componentMode", ["final"])[0]
    if component_mode not in CUSTOM_COMPONENT_MODES:
        raise ValueError("成绩模式必须是 final 或 component")

    return {
        "size": size,
        "classCount": class_count,
        "subjects": subjects,
        "profile": profile,
        "componentWeights": parse_component_weights_from_query(query),
        "rules": parse_rules_from_query(query),
        "useComponents": component_mode == "component",
    }


def load_default_students() -> list[Student]:
    return parse_score_csv(DATA_FILE.read_text(encoding="utf-8-sig"))


def rate(count: int, total: int) -> float:
    return round(count / total * 100, 1) if total else 0.0


def get_subject_names(students: list[Student]) -> list[str]:
    return list(students[0].scores.keys()) if students else []


def normalize_rules(rules: dict | None = None) -> dict[str, float]:
    merged = {**DEFAULT_RULES, **(rules or {})}
    normalized = {}
    for key, default_value in DEFAULT_RULES.items():
        try:
            value = float(merged.get(key, default_value))
        except (TypeError, ValueError) as exc:
            raise ValueError("分析规则必须是数字") from exc
        normalized[key] = value
    if not (0 <= normalized["passLine"] <= normalized["watchLine"] <= normalized["excellentLine"] <= 100):
        raise ValueError("规则需满足：及格线 ≤ 关注线 ≤ 优秀线，且范围为 0-100")
    if not (0 <= normalized["highRiskAverage"] <= 100):
        raise ValueError("高风险均分线必须在 0-100 范围内")
    if normalized["imbalanceLine"] < 0:
        raise ValueError("偏科阈值不能为负数")
    return normalized


def build_analysis(
    students: list[Student],
    component_weights: dict[str, float] | None = None,
    rules: dict | None = None,
) -> dict:
    component_weights = normalize_component_weights(component_weights)
    rules = normalize_rules(rules)
    subjects = get_subject_names(students)
    ranked = sorted(students, key=lambda item: item.total, reverse=True)
    ranks = {student.student_id: index for index, student in enumerate(ranked, start=1)}

    subject_stats = []
    for subject in subjects:
        values = [student.scores[subject] for student in students]
        subject_stats.append(
            {
                "subject": subject,
                "average": round(mean(values), 1),
                "max": max(values),
                "min": min(values),
                "passRate": rate(sum(score >= rules["passLine"] for score in values), len(values)),
                "excellentRate": rate(
                    sum(score >= rules["excellentLine"] for score in values), len(values)
                ),
            }
        )

    class_groups: dict[str, list[Student]] = {}
    for student in students:
        class_groups.setdefault(student.class_name, []).append(student)
    class_averages = {
        class_name: {
            subject: round(mean(member.scores[subject] for member in members), 1)
            for subject in subjects
        }
        for class_name, members in class_groups.items()
    }

    class_stats = []
    for class_name, members in sorted(class_groups.items()):
        class_stats.append(
            {
                "className": class_name,
                "studentCount": len(members),
                "average": round(mean(member.average for member in members), 1),
                "passRate": rate(
                    sum(
                        all(score >= rules["passLine"] for score in member.scores.values())
                        for member in members
                    ),
                    len(members),
                ),
                "topStudent": max(members, key=lambda member: member.total).name,
                "subjectAverages": class_averages[class_name],
            }
        )

    weak_students = []
    profiles = []
    for student in ranked:
        profile = build_student_profile(student, ranks[student.student_id], class_averages[student.class_name], subjects, rules)
        profiles.append(profile)
        if profile["riskLevel"] != "low":
            weak_students.append(
                {
                    "studentId": student.student_id,
                    "name": student.name,
                    "className": student.class_name,
                    "average": round(student.average, 1),
                    "riskLevel": profile["riskLevel"],
                    "weakSubjects": "、".join(item["subject"] for item in profile["weakSubjects"])
                    or "整体偏低",
                    "suggestion": profile["studyPlan"][0],
                }
            )

    distribution = build_score_distribution([student.total for student in students], len(subjects))
    risk_summary = {
        "low": sum(profile["riskLevel"] == "low" for profile in profiles),
        "medium": sum(profile["riskLevel"] == "medium" for profile in profiles),
        "high": sum(profile["riskLevel"] == "high" for profile in profiles),
    }
    teacher_actions = build_teacher_actions(subject_stats, weak_students, class_stats)
    honor_roll = build_honor_roll(ranked, ranks)
    improvement_targets = build_improvement_targets(profiles)
    subject_insights = build_subject_insights(subject_stats)
    class_diagnostics = build_class_diagnostics(class_stats, profiles)
    subject_diagnostics = build_subject_diagnostics(subject_stats, profiles, rules)
    score_component_info = build_score_component_info(students, subjects, component_weights)
    innovation_lab = build_innovation_lab(students, subject_stats, class_stats, profiles, weak_students, rules)
    learning_tiers = build_learning_tiers(profiles, rules)
    weekly_intervention = build_weekly_intervention(
        profiles, subject_diagnostics, learning_tiers, rules
    )
    report_sections = build_report_sections(
        students=students,
        subject_stats=subject_stats,
        class_diagnostics=class_diagnostics,
        subject_diagnostics=subject_diagnostics,
        risks=weak_students,
        teacher_actions=teacher_actions,
        honor_roll=honor_roll,
        improvement_targets=improvement_targets,
        score_component_info=score_component_info,
        rules=rules,
        innovation_lab=innovation_lab,
        learning_tiers=learning_tiers,
        weekly_intervention=weekly_intervention,
    )
    chart_data = build_chart_data(subject_stats, class_stats, distribution, risk_summary, profiles)

    returned_profiles = choose_returned_profiles(profiles)
    returned_students = ranked[:MAX_RETURNED_STUDENTS]
    returned_risks = weak_students[:MAX_RETURNED_RISKS]

    return {
        "summary": {
            "studentCount": len(students),
            "classCount": len(class_groups),
            "subjectCount": len(subjects),
            "overallAverage": round(mean(student.average for student in students), 1),
            "topStudent": ranked[0].name,
            "riskCount": len(weak_students),
            "highRiskCount": risk_summary["high"],
        },
        "scale": {
            "studentCount": len(students),
            "returnedStudents": len(returned_students),
            "returnedProfiles": len(returned_profiles),
            "returnedRisks": len(returned_risks),
            "isLargeDataset": len(students) > MAX_RETURNED_STUDENTS,
        },
        "subjectNames": subjects,
        "scoreComponentInfo": score_component_info,
        "rules": rules,
        "subjects": subject_stats,
        "classes": class_stats,
        "distribution": distribution,
        "riskSummary": risk_summary,
        "teacherActions": teacher_actions,
        "honorRoll": honor_roll,
        "improvementTargets": improvement_targets,
        "subjectInsights": subject_insights,
        "classDiagnostics": class_diagnostics,
        "subjectDiagnostics": subject_diagnostics,
        "innovationLab": innovation_lab,
        "learningTiers": learning_tiers,
        "weeklyIntervention": weekly_intervention,
        "reportSections": report_sections,
        "chartData": chart_data,
        "profiles": returned_profiles,
        "students": [
            {
                "rank": ranks[student.student_id],
                "studentId": student.student_id,
                "name": student.name,
                "className": student.class_name,
                "scores": student.scores,
                "components": student.components or {},
                "total": round(student.total, 1),
                "average": round(student.average, 1),
            }
            for student in returned_students
        ],
        "risks": returned_risks,
    }


def build_student_profile(
    student: Student,
    rank: int,
    class_averages: dict[str, float],
    subjects: list[str],
    rules: dict[str, float],
) -> dict:
    score_items = sorted(student.scores.items(), key=lambda item: item[1])
    weak_subjects = [
        {"subject": subject, "score": score, "gap": round(score - class_averages[subject], 1)}
        for subject, score in score_items
        if score < rules["watchLine"]
    ]
    strong_subjects = [
        {"subject": subject, "score": score, "gap": round(score - class_averages[subject], 1)}
        for subject, score in sorted(student.scores.items(), key=lambda item: item[1], reverse=True)
        if score >= rules["excellentLine"]
    ]
    imbalance = round(max(student.scores.values()) - min(student.scores.values()), 1)
    risk_level = judge_risk_level(student, weak_subjects, imbalance, rules)

    return {
        "studentId": student.student_id,
        "name": student.name,
        "className": student.class_name,
        "rank": rank,
        "total": round(student.total, 1),
        "average": round(student.average, 1),
        "scores": [
            {
                "subject": subject,
                "score": student.scores[subject],
                "classAverage": class_averages[subject],
                "gap": round(student.scores[subject] - class_averages[subject], 1),
            }
            for subject in subjects
        ],
        "strongSubjects": strong_subjects,
        "weakSubjects": weak_subjects,
        "imbalance": imbalance,
        "riskLevel": risk_level,
        "tags": build_profile_tags(student, weak_subjects, strong_subjects, imbalance, rules),
        "studyPlan": build_study_plan(student, weak_subjects, risk_level, rules),
    }


def choose_returned_profiles(profiles: list[dict]) -> list[dict]:
    if len(profiles) <= MAX_RETURNED_PROFILES:
        return profiles
    selected = []
    seen = set()
    for profile in profiles:
        if profile["riskLevel"] == "high" and profile["studentId"] not in seen:
            selected.append(profile)
            seen.add(profile["studentId"])
        if len(selected) >= MAX_RETURNED_PROFILES // 2:
            break
    for profile in profiles:
        if profile["studentId"] not in seen:
            selected.append(profile)
            seen.add(profile["studentId"])
        if len(selected) >= MAX_RETURNED_PROFILES:
            break
    return selected


def judge_risk_level(
    student: Student, weak_subjects: list[dict], imbalance: float, rules: dict[str, float]
) -> str:
    if student.average < rules["highRiskAverage"] or len(weak_subjects) >= 3:
        return "high"
    if student.average < rules["watchLine"] or weak_subjects or imbalance >= rules["imbalanceLine"]:
        return "medium"
    return "low"


def build_profile_tags(
    student: Student,
    weak_subjects: list[dict],
    strong_subjects: list[dict],
    imbalance: float,
    rules: dict[str, float],
) -> list[str]:
    tags = []
    if student.average >= rules["excellentLine"]:
        tags.append("高分稳定")
    elif student.average >= rules["watchLine"]:
        tags.append("基础较好")
    elif student.average >= rules["highRiskAverage"]:
        tags.append("中段提升")
    else:
        tags.append("基础薄弱")

    if imbalance >= rules["imbalanceLine"]:
        tags.append("偏科明显")
    if weak_subjects:
        tags.append("需要补弱")
    if len(strong_subjects) >= 2:
        tags.append("优势突出")
    return tags


def build_study_plan(
    student: Student, weak_subjects: list[dict], risk_level: str, rules: dict[str, float]
) -> list[str]:
    if weak_subjects:
        subjects = "、".join(item["subject"] for item in weak_subjects[:2])
        first = f"优先补强 {subjects}，每天安排 20 分钟错题回看。"
    elif student.average < rules["watchLine"]:
        first = "各科没有明显短板，但均分偏低，建议先提升作业订正质量。"
    else:
        first = "保持当前节奏，继续巩固优势科目。"

    if risk_level == "high":
        second = "建议教师一周内进行一次单独沟通，确认学习方法和作业完成情况。"
    elif risk_level == "medium":
        second = "建议加入班级帮扶名单，两周后复查薄弱科目变化。"
    else:
        second = "建议尝试拓展题或小组讲题，提升表达和迁移能力。"
    return [first, second, "每周末用 10 分钟记录本周最容易错的 3 类题型。"]


def build_score_distribution(totals: list[float], subject_count: int) -> list[dict]:
    max_total = subject_count * 100
    buckets = [
        (f"{round(max_total * 0.9)}+", lambda value: value >= max_total * 0.9),
        (f"{round(max_total * 0.8)}-{round(max_total * 0.9 - 1)}", lambda value: max_total * 0.8 <= value < max_total * 0.9),
        (f"{round(max_total * 0.7)}-{round(max_total * 0.8 - 1)}", lambda value: max_total * 0.7 <= value < max_total * 0.8),
        (f"{round(max_total * 0.6)}-{round(max_total * 0.7 - 1)}", lambda value: max_total * 0.6 <= value < max_total * 0.7),
        (f"<{round(max_total * 0.6)}", lambda value: value < max_total * 0.6),
    ]
    return [{"range": label, "count": sum(check(total) for total in totals)} for label, check in buckets]


def build_score_component_info(
    students: list[Student], subjects: list[str], component_weights: dict[str, float]
) -> dict:
    component_subjects = [subject for subject in subjects if students[0].components and subject in students[0].components]
    if not component_subjects:
        return {
            "enabled": False,
            "mode": "final",
            "description": "当前数据使用科目总评成绩列。",
            "weights": {},
            "subjects": [],
        }

    details = []
    for subject in component_subjects:
        component_averages = {}
        for component in component_weights:
            values = [
                student.components[subject][component]
                for student in students
                if student.components and subject in student.components
            ]
            component_averages[component] = round(mean(values), 1)
        details.append({"subject": subject, "componentAverages": component_averages})

    weights = {
        component: f"{round(weight * 100, 1):g}%"
        for component, weight in component_weights.items()
    }
    formula = " + ".join(f"{component}{weights[component]}" for component in component_weights)
    return {
        "enabled": True,
        "mode": "component",
        "description": f"当前数据启用过程性成绩：系统已按 {formula} 自动合成课程总评。",
        "weights": weights,
        "subjects": details,
    }


def build_teacher_actions(subject_stats: list[dict], risks: list[dict], class_stats: list[dict]) -> list[str]:
    weakest_subject = min(subject_stats, key=lambda item: item["average"])
    weakest_class = min(class_stats, key=lambda item: item["average"])
    high_risk_count = sum(item["riskLevel"] == "high" for item in risks)
    return [
        f"优先关注 {weakest_subject['subject']}，该科平均分 {weakest_subject['average']}，可安排一次专题讲评。",
        f"{weakest_class['className']} 均分相对较低，建议对比优秀班级作业完成和错题整理情况。",
        f"当前高风险学生 {high_risk_count} 人，中风险及以上 {len(risks)} 人，建议建立两周跟踪表。",
    ]


def build_honor_roll(ranked: list[Student], ranks: dict[str, int]) -> list[dict]:
    results = []
    for student in ranked[:5]:
        best_subject, best_score = max(student.scores.items(), key=lambda item: item[1])
        results.append(
            {
                "rank": ranks[student.student_id],
                "name": student.name,
                "className": student.class_name,
                "total": round(student.total, 1),
                "average": round(student.average, 1),
                "bestSubject": best_subject,
                "bestScore": best_score,
            }
        )
    return results


def build_improvement_targets(profiles: list[dict]) -> list[dict]:
    candidates = []
    for profile in profiles:
        if profile["riskLevel"] == "low":
            continue
        weakest = profile["weakSubjects"][0] if profile["weakSubjects"] else min(
            profile["scores"], key=lambda item: item["score"]
        )
        candidates.append(
            {
                "name": profile["name"],
                "className": profile["className"],
                "riskLevel": profile["riskLevel"],
                "average": profile["average"],
                "focusSubject": weakest["subject"],
                "focusScore": weakest["score"],
                "nextGoal": min(100, round(weakest["score"] + 8, 1)),
            }
        )
    return sorted(candidates, key=lambda item: (item["average"], item["focusScore"]))[:6]


def build_subject_insights(subject_stats: list[dict]) -> list[dict]:
    ordered = sorted(subject_stats, key=lambda item: item["average"])
    insights = []
    for index, subject in enumerate(ordered, start=1):
        if index == 1:
            advice = "优先讲评基础题和高频错题。"
        elif subject["passRate"] < 80:
            advice = "建议安排分层练习，先保证及格面。"
        elif subject["excellentRate"] >= 40:
            advice = "优秀率较高，可加入拓展题训练。"
        else:
            advice = "保持常规复习节奏，关注中段学生提升。"
        insights.append(
            {
                "subject": subject["subject"],
                "average": subject["average"],
                "passRate": subject["passRate"],
                "excellentRate": subject["excellentRate"],
                "advice": advice,
            }
        )
    return insights


def build_class_diagnostics(class_stats: list[dict], profiles: list[dict]) -> list[dict]:
    ranked_classes = sorted(class_stats, key=lambda item: item["average"], reverse=True)
    diagnostics = []
    for rank, class_info in enumerate(ranked_classes, start=1):
        members = [profile for profile in profiles if profile["className"] == class_info["className"]]
        risk_count = sum(profile["riskLevel"] != "low" for profile in members)
        high_risk_count = sum(profile["riskLevel"] == "high" for profile in members)
        weak_subject, weak_average = min(
            class_info["subjectAverages"].items(), key=lambda item: item[1]
        )
        strong_subject, strong_average = max(
            class_info["subjectAverages"].items(), key=lambda item: item[1]
        )
        if high_risk_count:
            advice = "先处理高风险学生，建议建立一对一跟踪表。"
        elif risk_count:
            advice = "适合开展小组帮扶，重点观察中段学生。"
        elif class_info["average"] >= 85:
            advice = "整体基础较好，可以增加拓展题和讲题展示。"
        else:
            advice = "保持常规复习节奏，关注薄弱科目稳定提升。"

        diagnostics.append(
            {
                "rank": rank,
                "className": class_info["className"],
                "studentCount": class_info["studentCount"],
                "average": class_info["average"],
                "passRate": class_info["passRate"],
                "topStudent": class_info["topStudent"],
                "riskCount": risk_count,
                "highRiskCount": high_risk_count,
                "weakSubject": weak_subject,
                "weakAverage": weak_average,
                "strongSubject": strong_subject,
                "strongAverage": strong_average,
                "advice": advice,
            }
        )
    return diagnostics


def build_subject_diagnostics(
    subject_stats: list[dict], profiles: list[dict], rules: dict[str, float]
) -> list[dict]:
    diagnostics = []
    for subject in sorted(subject_stats, key=lambda item: item["average"]):
        weak_students = []
        excellent_students = []
        for profile in profiles:
            score = next(item["score"] for item in profile["scores"] if item["subject"] == subject["subject"])
            if score < rules["watchLine"]:
                weak_students.append(
                    {
                        "name": profile["name"],
                        "className": profile["className"],
                        "score": score,
                        "riskLevel": profile["riskLevel"],
                    }
                )
            if score >= rules["excellentLine"]:
                excellent_students.append(
                    {
                        "name": profile["name"],
                        "className": profile["className"],
                        "score": score,
                    }
                )

        if subject["average"] < 70:
            advice = "平均分偏低，建议先回到基础概念和典型例题。"
        elif subject["passRate"] < 80:
            advice = "及格率不足，建议分层布置基础巩固练习。"
        elif subject["excellentRate"] >= 40:
            advice = "优秀率较高，可以安排拓展题和学生讲题。"
        else:
            advice = "整体表现稳定，建议用错题复盘保持质量。"

        diagnostics.append(
            {
                "subject": subject["subject"],
                "average": subject["average"],
                "max": subject["max"],
                "min": subject["min"],
                "passRate": subject["passRate"],
                "excellentRate": subject["excellentRate"],
                "weakStudents": sorted(weak_students, key=lambda item: item["score"])[:8],
                "excellentStudents": sorted(
                    excellent_students, key=lambda item: item["score"], reverse=True
                )[:5],
                "advice": advice,
            }
        )
    return diagnostics


def build_learning_tiers(profiles: list[dict], rules: dict[str, float]) -> list[dict]:
    tier_specs = [
        {
            "key": "foundation",
            "name": "基础支持组",
            "description": "优先补齐核心概念和高频基础题，建立每日反馈。",
            "homework": "基础题 6 道 + 当日错题订正 + 1 道口述讲解",
            "teacherAction": "每周至少两次短反馈，先看正确率，再逐步提高速度。",
        },
        {
            "key": "consolidation",
            "name": "巩固提升组",
            "description": "围绕薄弱课程做专题训练，减少会而不稳的问题。",
            "homework": "中档题 5 道 + 薄弱课程专题 2 道 + 错因标签",
            "teacherAction": "按薄弱课程组队互助，两周后用同口径数据复查。",
        },
        {
            "key": "extension",
            "name": "拓展挑战组",
            "description": "保持优势课程稳定，增加综合题、开放题和讲题任务。",
            "homework": "综合题 3 道 + 拓展题 2 道 + 1 次同伴讲题",
            "teacherAction": "安排方法分享和同伴辅导，避免只追求重复刷题。",
        },
    ]
    grouped: dict[str, list[dict]] = {item["key"]: [] for item in tier_specs}
    for profile in profiles:
        if profile["riskLevel"] == "high" or profile["average"] < rules["watchLine"]:
            tier = "foundation"
        elif profile["riskLevel"] == "medium" or profile["average"] < rules["excellentLine"]:
            tier = "consolidation"
        else:
            tier = "extension"
        grouped[tier].append(profile)

    result = []
    for spec in tier_specs:
        members = sorted(grouped[spec["key"]], key=lambda item: item["average"])
        weak_counts: dict[str, int] = {}
        for member in members:
            for subject in member.get("weakSubjects", []):
                weak_counts[subject["subject"]] = weak_counts.get(subject["subject"], 0) + 1
        focus_subject = (
            max(weak_counts.items(), key=lambda item: item[1])[0] if weak_counts else "综合能力"
        )
        result.append(
            {
                **spec,
                "studentCount": len(members),
                "average": round(mean(item["average"] for item in members), 1) if members else 0,
                "focusSubject": focus_subject,
                "students": [
                    {
                        "studentId": item["studentId"],
                        "name": item["name"],
                        "className": item["className"],
                        "average": item["average"],
                        "riskLevel": item["riskLevel"],
                    }
                    for item in members[:12]
                ],
            }
        )
    return result


def build_weekly_intervention(
    profiles: list[dict],
    subject_diagnostics: list[dict],
    learning_tiers: list[dict],
    rules: dict[str, float],
) -> list[dict]:
    high_risk = sum(item["riskLevel"] == "high" for item in profiles)
    weak_subject = subject_diagnostics[0]["subject"]
    foundation_count = next(
        (item["studentCount"] for item in learning_tiers if item["key"] == "foundation"), 0
    )
    return [
        {
            "day": "第 1 天",
            "title": "确认重点名单",
            "action": f"核对 {high_risk} 名高风险学生和 {foundation_count} 名基础支持组学生，记录主要原因。",
            "evidence": "形成可勾选的重点学生清单。",
        },
        {
            "day": "第 2 天",
            "title": "短板课程微诊断",
            "action": f"围绕 {weak_subject} 安排 10-15 分钟基础小测，区分概念、计算和审题问题。",
            "evidence": "为每名学生标记一个主要错因。",
        },
        {
            "day": "第 3 天",
            "title": "分层任务落地",
            "action": "按基础支持、巩固提升、拓展挑战三组布置不同难度任务。",
            "evidence": "记录完成率和订正率，不只记录最终分数。",
        },
        {
            "day": "第 4-5 天",
            "title": "同伴互助与反馈",
            "action": "安排跨层讲题和教师短反馈，重点观察原来低于关注线的课程。",
            "evidence": f"观察是否接近或超过 {rules['watchLine']} 分关注线。",
        },
        {
            "day": "第 6 天",
            "title": "同口径复测",
            "action": "使用相近难度题目复测，避免题目难度变化造成假提升。",
            "evidence": "保留复测 CSV，用于历史记录对比。",
        },
        {
            "day": "第 7 天",
            "title": "复盘并生成报告",
            "action": "重新导入数据，比较风险人数、薄弱课程和分层人数变化。",
            "evidence": "导出 Markdown 报告并制定下一周计划。",
        },
    ]


def build_innovation_lab(
    students: list[Student],
    subject_stats: list[dict],
    class_stats: list[dict],
    profiles: list[dict],
    risks: list[dict],
    rules: dict[str, float],
) -> dict:
    student_count = len(students)
    averages = [profile["average"] for profile in profiles]
    risk_rate = len(risks) / max(student_count, 1)
    high_risk_rate = sum(profile["riskLevel"] == "high" for profile in profiles) / max(student_count, 1)
    subject_spread = max(item["average"] for item in subject_stats) - min(item["average"] for item in subject_stats)
    class_spread = max(item["average"] for item in class_stats) - min(item["average"] for item in class_stats)
    low_pass_subjects = sum(item["passRate"] < 70 for item in subject_stats)
    health_score = round(
        max(
            0,
            min(
                100,
                100
                - risk_rate * 28
                - high_risk_rate * 18
                - subject_spread * 0.6
                - class_spread * 0.7
                - low_pass_subjects * 4,
            ),
        ),
        1,
    )
    if health_score >= 85:
        health_level = "稳定"
    elif health_score >= 70:
        health_level = "可关注"
    elif health_score >= 55:
        health_level = "需干预"
    else:
        health_level = "高优先级"

    weakest_subject = min(subject_stats, key=lambda item: item["average"])
    best_subject = max(subject_stats, key=lambda item: item["average"])
    weakest_class = min(class_stats, key=lambda item: item["average"])
    best_class = max(class_stats, key=lambda item: item["average"])
    median_average = round(median(averages), 1)
    simulation = build_target_simulation(profiles, rules)
    anomalies = build_anomaly_insights(subject_stats, class_stats, profiles, rules)
    briefing = [
        f"本次数据健康度为 {health_score} 分，系统判断为“{health_level}”。",
        f"课程层面最需要关注的是 {weakest_subject['subject']}，均分 {weakest_subject['average']}；当前优势课程是 {best_subject['subject']}。",
        f"班级层面 {best_class['className']} 表现最好，{weakest_class['className']} 更适合作为后续帮扶观察对象。",
        f"预警名单共有 {len(risks)} 人，建议先处理高风险学生，再处理单科薄弱学生。",
        simulation[1]["message"] if len(simulation) > 1 else simulation[0]["message"],
    ]

    return {
        "title": "智能洞察实验室",
        "healthScore": health_score,
        "healthLevel": health_level,
        "cards": [
            {
                "title": "数据健康度",
                "value": health_score,
                "unit": "分",
                "level": health_level,
                "explain": f"综合风险占比、班级差距和课程差距计算，当前状态为“{health_level}”。",
            },
            {
                "title": "最大短板",
                "value": weakest_subject["subject"],
                "unit": "",
                "level": f"均分 {weakest_subject['average']}",
                "explain": f"与优势课程 {best_subject['subject']} 相差 {round(best_subject['average'] - weakest_subject['average'], 1)} 分。",
            },
            {
                "title": "班级差距",
                "value": round(best_class["average"] - weakest_class["average"], 1),
                "unit": "分",
                "level": f"{best_class['className']} vs {weakest_class['className']}",
                "explain": "用于判断是否需要跨班级共享学习方法或补弱资源。",
            },
            {
                "title": "中位表现",
                "value": median_average,
                "unit": "分",
                "level": "学生中位均分",
                "explain": "相比单看平均分，中位数能减少极端分数对判断的影响。",
            },
        ],
        "targetSimulation": simulation,
        "anomalies": anomalies,
        "briefing": briefing,
    }


def build_target_simulation(profiles: list[dict], rules: dict[str, float]) -> list[dict]:
    simulations = []
    for boost in (5, 10, 15):
        improved = 0
        converted = 0
        affected_subjects: dict[str, int] = {}
        for profile in profiles:
            weak_subjects = profile.get("weakSubjects", [])
            if not weak_subjects:
                continue
            focus = min(weak_subjects, key=lambda item: item["score"])
            next_score = min(100, focus["score"] + boost)
            if focus["score"] < rules["watchLine"] <= next_score:
                converted += 1
            if next_score > focus["score"]:
                improved += 1
                affected_subjects[focus["subject"]] = affected_subjects.get(focus["subject"], 0) + 1
        focus_subject = max(affected_subjects.items(), key=lambda item: item[1])[0] if affected_subjects else "暂无"
        simulations.append(
            {
                "boost": boost,
                "students": improved,
                "converted": converted,
                "focusSubject": focus_subject,
                "message": f"若每名薄弱学生的最低薄弱科目提升 {boost} 分，预计 {converted} 人可越过关注线。",
            }
        )
    return simulations


def build_anomaly_insights(
    subject_stats: list[dict],
    class_stats: list[dict],
    profiles: list[dict],
    rules: dict[str, float],
) -> list[dict]:
    anomalies = []
    for subject in subject_stats:
        spread = round(subject["max"] - subject["min"], 1)
        if spread >= 45:
            anomalies.append(
                {
                    "type": "课程分化",
                    "level": "high" if spread >= 60 else "medium",
                    "title": f"{subject['subject']} 分数跨度较大",
                    "detail": f"最高分 {subject['max']}，最低分 {subject['min']}，跨度 {spread} 分，适合分层练习。",
                }
            )
        if subject["passRate"] < 65:
            anomalies.append(
                {
                    "type": "通过率预警",
                    "level": "high",
                    "title": f"{subject['subject']} 及格率偏低",
                    "detail": f"当前及格率 {subject['passRate']}%，建议优先回到基础题型和错题复盘。",
                }
            )

    if len(class_stats) > 1:
        ordered = sorted(class_stats, key=lambda item: item["average"])
        gap = round(ordered[-1]["average"] - ordered[0]["average"], 1)
        if gap >= 8:
            anomalies.append(
                {
                    "type": "班级差距",
                    "level": "medium" if gap < 15 else "high",
                    "title": "班级之间存在明显差距",
                    "detail": f"{ordered[-1]['className']} 与 {ordered[0]['className']} 均分相差 {gap} 分，可做班级经验对照。",
                }
            )

    imbalance_students = [profile for profile in profiles if profile.get("imbalance", 0) >= rules["imbalanceLine"]]
    if imbalance_students:
        anomalies.append(
            {
                "type": "偏科识别",
                "level": "medium",
                "title": "存在明显偏科学生",
                "detail": f"检测到 {len(imbalance_students)} 名学生科目差距超过 {rules['imbalanceLine']} 分，建议优先查看学生画像。",
            }
        )

    if not anomalies:
        anomalies.append(
            {
                "type": "数据稳定",
                "level": "low",
                "title": "未发现明显异常结构",
                "detail": "当前数据整体较平稳，可以重点展示优秀样本和学习经验迁移。",
            }
        )
    return anomalies[:6]


def build_report_sections(
    students: list[Student],
    subject_stats: list[dict],
    class_diagnostics: list[dict],
    subject_diagnostics: list[dict],
    risks: list[dict],
    teacher_actions: list[str],
    honor_roll: list[dict],
    improvement_targets: list[dict],
    score_component_info: dict,
    rules: dict[str, float],
    innovation_lab: dict | None = None,
    learning_tiers: list[dict] | None = None,
    weekly_intervention: list[dict] | None = None,
) -> list[dict]:
    weakest_subject = min(subject_stats, key=lambda item: item["average"])
    best_class = class_diagnostics[0]
    risk_lines = [
        f"{item['name']}（{item['className']}）：{item['riskLevel']}，{item['weakSubjects']}"
        for item in risks[:8]
    ] or ["当前没有中高风险学生。"]
    class_lines = [
        f"{item['className']}：均分 {item['average']}，短板 {item['weakSubject']}，风险 {item['riskCount']} 人"
        for item in class_diagnostics
    ]
    subject_lines = [
        f"{item['subject']}：均分 {item['average']}，薄弱学生 {len(item['weakStudents'])} 人，{item['advice']}"
        for item in subject_diagnostics
    ]
    honor_lines = [
        f"第 {item['rank']} 名 {item['name']}：总分 {item['total']}，优势科目 {item['bestSubject']}"
        for item in honor_roll
    ]
    improvement_lines = [
        f"{item['name']}：重点提升 {item['focusSubject']}，当前 {item['focusScore']}，目标 {item['nextGoal']}"
        for item in improvement_targets
    ] or ["当前没有需要优先帮扶的学生。"]
    component_lines = [score_component_info["description"]]
    if score_component_info["enabled"]:
        component_lines.append(
            "权重设置：" + "，".join(
                f"{component}{weight}" for component, weight in score_component_info["weights"].items()
            )
        )
        component_lines.extend(
            f"{item['subject']} 分项均分："
            + "，".join(f"{component}{score}" for component, score in item["componentAverages"].items())
            for item in score_component_info["subjects"][:6]
        )
    rule_lines = [
        f"及格线：{rules['passLine']} 分。",
        f"关注线：{rules['watchLine']} 分，低于该线会进入薄弱科目。",
        f"优秀线：{rules['excellentLine']} 分。",
        f"高风险均分线：{rules['highRiskAverage']} 分。",
        f"偏科阈值：最高分与最低分相差 {rules['imbalanceLine']} 分及以上。",
    ]
    innovation_lines = ["当前未生成智能洞察。"]
    if innovation_lab:
        innovation_lines = [
            f"数据健康度：{innovation_lab['healthScore']} 分，状态为 {innovation_lab['healthLevel']}。",
            *innovation_lab["briefing"],
            *[item["message"] for item in innovation_lab["targetSimulation"]],
        ]
    tier_lines = [
        f"{item['name']}：{item['studentCount']} 人，组内均分 {item['average']}，重点 {item['focusSubject']}；{item['homework']}"
        for item in (learning_tiers or [])
    ] or ["当前未生成分层教学方案。"]
    intervention_lines = [
        f"{item['day']} {item['title']}：{item['action']} 验收：{item['evidence']}"
        for item in (weekly_intervention or [])
    ] or ["当前未生成周干预计划。"]

    return [
        {
            "title": "项目背景",
            "lines": [
                "教师拿到成绩表后，需要快速完成统计、诊断和后续教学安排。",
                "本系统把原始 CSV 成绩表转化为可视化工作台和可导出的分析报告。",
            ],
        },
        {
            "title": "数据概况",
            "lines": [
                f"本次数据共 {len(students)} 名学生。",
                f"整体最薄弱科目是 {weakest_subject['subject']}，平均分 {weakest_subject['average']}。",
                f"综合表现最好的班级是 {best_class['className']}，均分 {best_class['average']}。",
            ],
        },
        {"title": "成绩构成", "lines": component_lines},
        {"title": "分析规则", "lines": rule_lines},
        {"title": "智能洞察", "lines": innovation_lines},
        {"title": "分层教学方案", "lines": tier_lines},
        {"title": "7 天干预计划", "lines": intervention_lines},
        {"title": "班级分析", "lines": class_lines},
        {"title": "科目分析", "lines": subject_lines},
        {"title": "优秀学生榜", "lines": honor_lines},
        {"title": "重点帮扶名单", "lines": improvement_lines},
        {"title": "学情预警", "lines": risk_lines},
        {"title": "教师行动建议", "lines": teacher_actions},
        {
            "title": "后续计划",
            "lines": [
                "建议两周后使用同格式 CSV 再次分析，观察风险学生和薄弱科目变化。",
                "后续可以扩展历史趋势、PDF 报告和分层作业推荐。",
            ],
        },
    ]


def build_chart_data(
    subject_stats: list[dict],
    class_stats: list[dict],
    distribution: list[dict],
    risk_summary: dict[str, int],
    profiles: list[dict],
) -> dict:
    top_students = sorted(profiles, key=lambda item: item["total"], reverse=True)[:10]
    bottom_students = sorted(profiles, key=lambda item: item["total"])[:10]
    subject_names = [item["subject"] for item in subject_stats]
    subject_values = {
        subject: [
            next(score["score"] for score in profile["scores"] if score["subject"] == subject)
            for profile in profiles
        ]
        for subject in subject_names
    }
    overall_average = round(mean(profile["average"] for profile in profiles), 1)
    subject_average_mean = mean(item["average"] for item in subject_stats)
    subject_boxes = []
    for subject, values in subject_values.items():
        ordered = sorted(values)
        subject_boxes.append(
            {
                "label": subject,
                "min": min(ordered),
                "q1": percentile(ordered, 25),
                "median": round(median(ordered), 1),
                "q3": percentile(ordered, 75),
                "max": max(ordered),
            }
        )
    class_risk_counts = []
    for class_info in class_stats:
        class_profiles = [profile for profile in profiles if profile["className"] == class_info["className"]]
        class_risk_counts.append(
            {
                "className": class_info["className"],
                "high": sum(profile["riskLevel"] == "high" for profile in class_profiles),
                "medium": sum(profile["riskLevel"] == "medium" for profile in class_profiles),
                "low": sum(profile["riskLevel"] == "low" for profile in class_profiles),
            }
        )
    class_risk_values = [item["high"] + item["medium"] for item in class_risk_counts]
    class_subject_matrix = [
        [class_info["subjectAverages"][subject] for subject in subject_names]
        for class_info in class_stats
    ]
    subject_gap_values = [round(item["average"] - subject_average_mean, 1) for item in subject_stats]
    top_bottom_students = top_students[:5] + list(reversed(bottom_students[:5]))
    return {
        "subjectAverage": {
            "labels": [item["subject"] for item in subject_stats],
            "values": [item["average"] for item in subject_stats],
            "title": "各科平均分",
        },
        "subjectPassRate": {
            "labels": [item["subject"] for item in subject_stats],
            "values": [item["passRate"] for item in subject_stats],
            "title": "各科及格率",
        },
        "subjectExcellentRate": {
            "labels": [item["subject"] for item in subject_stats],
            "values": [item["excellentRate"] for item in subject_stats],
            "title": "各科优秀率",
        },
        "subjectMax": {
            "labels": [item["subject"] for item in subject_stats],
            "values": [item["max"] for item in subject_stats],
            "title": "各科最高分",
        },
        "subjectMin": {
            "labels": [item["subject"] for item in subject_stats],
            "values": [item["min"] for item in subject_stats],
            "title": "各科最低分",
        },
        "subjectRange": {
            "labels": [item["subject"] for item in subject_stats],
            "values": [round(item["max"] - item["min"], 1) for item in subject_stats],
            "title": "科目分差极差",
            "detail": "展示每门课最高分与最低分的差距，差距越大越需要分层教学。",
        },
        "subjectQuality": {
            "labels": [item["subject"] for item in subject_stats],
            "values": [item["passRate"] for item in subject_stats],
            "series": [
                {"name": "及格率", "values": [item["passRate"] for item in subject_stats]},
                {"name": "优秀率", "values": [item["excellentRate"] for item in subject_stats]},
                {
                    "name": "待关注率",
                    "values": [round(100 - item["passRate"], 1) for item in subject_stats],
                },
            ],
            "title": "科目质量结构",
            "detail": "同时比较及格率、优秀率和待关注比例。",
        },
        "subjectBox": {
            "labels": subject_names,
            "values": [item["median"] for item in subject_boxes],
            "boxes": subject_boxes,
            "title": "科目箱线分布",
            "detail": "展示最低分、四分位数、中位数和最高分，适合讲成绩离散程度。",
        },
        "subjectGapFromAverage": {
            "labels": subject_names,
            "values": subject_gap_values,
            "title": "科目均分偏离",
            "detail": "以全部科目均分为基准，观察哪些课高于或低于整体水平。",
        },
        "subjectScatter": {
            "labels": subject_names,
            "values": [item["average"] for item in subject_stats],
            "points": [
                {
                    "label": item["subject"],
                    "x": item["average"],
                    "y": item["passRate"],
                    "r": max(6, item["excellentRate"] / 4),
                    "value": item["excellentRate"],
                }
                for item in subject_stats
            ],
            "title": "科目均分-及格率散点",
            "detail": "横轴均分，纵轴及格率，圆点大小代表优秀率。",
        },
        "classAverage": {
            "labels": [item["className"] for item in class_stats],
            "values": [item["average"] for item in class_stats],
            "title": "班级均分对比",
        },
        "classPassRate": {
            "labels": [item["className"] for item in class_stats],
            "values": [item["passRate"] for item in class_stats],
            "title": "班级全科及格率",
        },
        "classStudentCount": {
            "labels": [item["className"] for item in class_stats],
            "values": [item["studentCount"] for item in class_stats],
            "title": "班级人数对比",
        },
        "classQuality": {
            "labels": [item["className"] for item in class_stats],
            "values": [item["average"] for item in class_stats],
            "series": [
                {"name": "班级均分", "values": [item["average"] for item in class_stats]},
                {"name": "全科及格率", "values": [item["passRate"] for item in class_stats]},
                {"name": "中高风险人数", "values": class_risk_values},
            ],
            "title": "班级质量对比",
            "detail": "把均分、全科及格率和中高风险人数放在一起对比。",
        },
        "classSubjectHeatmap": {
            "labels": [item["className"] for item in class_stats],
            "values": [item["average"] for item in class_stats],
            "xLabels": subject_names,
            "yLabels": [item["className"] for item in class_stats],
            "matrix": class_subject_matrix,
            "title": "班级-科目热力图",
            "detail": "颜色越深代表该班该科均分越高，适合快速定位班级短板。",
        },
        "classSpread": {
            "labels": [item["className"] for item in class_stats],
            "values": [
                round(max(item["subjectAverages"].values()) - min(item["subjectAverages"].values()), 1)
                for item in class_stats
            ],
            "title": "班级偏科跨度",
            "detail": "展示每个班最强科目与最弱科目的差距。",
        },
        "classScatter": {
            "labels": [item["className"] for item in class_stats],
            "values": [item["average"] for item in class_stats],
            "points": [
                {
                    "label": item["className"],
                    "x": item["average"],
                    "y": item["passRate"],
                    "r": max(6, class_risk_values[index] + 5),
                    "value": class_risk_values[index],
                }
                for index, item in enumerate(class_stats)
            ],
            "title": "班级均分-及格率气泡",
            "detail": "横轴均分，纵轴全科及格率，气泡大小代表中高风险人数。",
        },
        "scoreDistribution": {
            "labels": [item["range"] for item in distribution],
            "values": [item["count"] for item in distribution],
            "title": "总分分布",
        },
        "riskPie": {
            "labels": ["低风险", "中风险", "高风险"],
            "values": [risk_summary["low"], risk_summary["medium"], risk_summary["high"]],
            "title": "风险结构",
        },
        "topStudents": {
            "labels": [item["name"] for item in top_students],
            "values": [item["total"] for item in top_students],
            "title": "前十名总分",
        },
        "topBottomStudents": {
            "labels": [item["name"] for item in top_bottom_students],
            "values": [item["total"] for item in top_bottom_students],
            "title": "头部与尾部学生对比",
            "detail": "同时展示前五名和后五名，适合讲分层帮扶。",
        },
        "overallGauge": {
            "labels": ["总体均分"],
            "values": [overall_average],
            "title": "总体均分仪表盘",
            "detail": "用仪表盘快速展示当前数据集整体水平。",
        },
        "classRisk": {
            "labels": [item["className"] for item in class_risk_counts],
            "values": class_risk_values,
            "high": [item["high"] for item in class_risk_counts],
            "medium": [item["medium"] for item in class_risk_counts],
            "low": [item["low"] for item in class_risk_counts],
            "series": [
                {"name": "高风险", "values": [item["high"] for item in class_risk_counts]},
                {"name": "中风险", "values": [item["medium"] for item in class_risk_counts]},
                {"name": "低风险", "values": [item["low"] for item in class_risk_counts]},
            ],
            "title": "班级风险人数对比",
            "detail": "支持堆叠图展示高、中、低风险人数结构。",
        },
    }


def percentile(values: list[float], percent: float) -> float:
    if not values:
        return 0
    if len(values) == 1:
        return round(values[0], 1)
    ordered = sorted(values)
    position = (len(ordered) - 1) * percent / 100
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return round(ordered[lower] + (ordered[upper] - ordered[lower]) * fraction, 1)


def generate_demo_students(size: int) -> list[Student]:
    random.seed(size)
    first_names = ["陈", "林", "周", "吴", "黄", "郑", "许", "王", "刘", "赵", "孙", "何", "唐", "徐", "马", "朱", "高", "梁"]
    second_names = ["一鸣", "若溪", "子航", "嘉宁", "思远", "雨桐", "安然", "梓涵", "晨曦", "明轩", "怡然", "亦辰", "语嫣", "浩然", "嘉言", "可欣", "铭泽", "若安"]
    class_count = max(10, min(60, size // 45))
    class_names = [f"高一{index + 1}班" for index in range(class_count)]
    class_offsets = {
        class_name: random.randint(-8, 8)
        for class_name in class_names
    }
    subject_offsets = {
        "语文": 4,
        "数学": 1,
        "英语": 2,
        "物理": -5,
        "化学": -3,
    }

    students = []
    for index in range(size):
        class_name = class_names[index % class_count]
        base = random.gauss(75 + class_offsets[class_name], 11)
        if index % 37 == 0:
            base -= random.randint(12, 20)
        if index % 53 == 0:
            base += random.randint(8, 14)
        scores = {}
        for subject in SUBJECTS:
            score = base + subject_offsets[subject] + random.gauss(0, 7)
            if index % 41 == 0 and subject in {"物理", "化学"}:
                score -= random.randint(10, 18)
            scores[subject] = float(max(0, min(100, round(score))))
        students.append(
            Student(
                student_id=f"26{index + 1:05d}",
                name=f"{first_names[index % len(first_names)]}{second_names[(index * 7) % len(second_names)]}",
                class_name=class_name,
                scores=scores,
            )
        )
    return students


def generate_custom_students(
    size: int,
    class_count: int,
    subjects: list[str],
    profile: str = "balanced",
    component_weights: dict[str, float] | None = None,
    use_components: bool = False,
) -> list[Student]:
    component_weights = normalize_component_weights(component_weights)
    random.seed(size * 97 + class_count * 13 + len(subjects))
    size = max(1, min(size, 20000))
    class_count = max(1, min(class_count, 200))
    subjects = [subject.strip() for subject in subjects if subject.strip()][:20] or SUBJECTS

    first_names = ["陈", "林", "周", "吴", "黄", "郑", "许", "王", "刘", "赵", "孙", "何", "唐", "徐", "马", "朱", "高", "梁", "谢", "宋"]
    second_names = ["一鸣", "若溪", "子航", "嘉宁", "思远", "雨桐", "安然", "梓涵", "晨曦", "明轩", "怡然", "亦辰", "语嫣", "浩然", "嘉言", "可欣", "铭泽", "若安", "景行", "书宁"]
    class_names = [f"{index + 1}班" for index in range(class_count)]
    if any(subject in {"高等数学", "线性代数", "概率论与数理统计", "大学英语", "程序设计基础"} for subject in subjects):
        class_names = [f"专业{index + 1}班" for index in range(class_count)]

    subject_offsets = {
        subject: random.randint(-6, 6)
        for subject in subjects
    }
    if profile == "partial" and subjects:
        subject_offsets[subjects[0]] = subject_offsets.get(subjects[0], 0) - 14
    if profile == "university":
        subject_offsets = {
            subject: (-5 if index < 3 else random.randint(-2, 5))
            for index, subject in enumerate(subjects)
        }
    class_offsets = {
        class_name: random.randint(-7, 7)
        for class_name in class_names
    }
    profile_base = {
        "balanced": 76,
        "risk": 66,
        "excellent": 86,
        "gap": 74,
        "partial": 76,
        "polarized": 75,
        "university": 78,
    }.get(profile, 76)

    students = []
    for index in range(size):
        class_name = class_names[index % class_count]
        base = random.gauss(profile_base + class_offsets[class_name], 10)
        if profile == "gap":
            base += (index % class_count) * 1.5
        if profile == "risk" and index % 5 == 0:
            base -= random.randint(8, 16)
        if profile == "excellent" and index % 7 == 0:
            base += random.randint(4, 9)
        if profile == "polarized":
            base += random.choice([-18, -12, 12, 18])
        if profile == "university" and index % 9 == 0:
            base -= random.randint(5, 12)

        scores = {}
        components = {}
        for subject in subjects:
            score = base + subject_offsets[subject] + random.gauss(0, 6)
            if index % 29 == 0 and subject == subjects[0]:
                score -= random.randint(10, 18)
            if profile == "partial" and subject == subjects[0]:
                score -= random.randint(6, 14)
            if profile == "polarized" and index % 6 == 0 and subject == subjects[-1]:
                score += random.randint(8, 14)
            final_score = float(max(0, min(100, round(score, 1))))
            if use_components:
                subject_components = {}
                for component in component_weights:
                    component_score = final_score + random.gauss(0, 5)
                    subject_components[component] = float(max(0, min(100, round(component_score, 1))))
                final_score = round(
                    sum(subject_components[component] * component_weights[component] for component in component_weights),
                    1,
                )
                components[subject] = subject_components
            scores[subject] = final_score
        students.append(
            Student(
                student_id=f"C{index + 1:06d}",
                name=f"{first_names[index % len(first_names)]}{second_names[(index * 5) % len(second_names)]}",
                class_name=class_name,
                scores=scores,
                components=components or None,
            )
        )
    return students


def render_index(page_id: str = "overview", page_title: str = "总览", page_description: str = "") -> str:
    analysis = build_analysis(load_default_students())
    headers = "\n".join(f"<th>{subject}</th>" for subject in SUBJECTS)
    return (
        TEMPLATE_FILE.read_text(encoding="utf-8")
        .replace("__SUBJECT_HEADERS__", headers)
        .replace("__ANALYSIS_JSON__", json.dumps(analysis, ensure_ascii=False))
        .replace("__SUBJECTS_JSON__", json.dumps(SUBJECTS, ensure_ascii=False))
        .replace("__PAGE_ID__", page_id)
        .replace("__PAGE_TITLE__", page_title)
        .replace("__PAGE_DESCRIPTION__", page_description)
    )


class ScoreRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        try:
            path = unquote(urlparse(self.path).path)
            if path in PAGE_ROUTES:
                page_id, page_title, page_description = PAGE_ROUTES[path]
                self.send_text(render_index(page_id, page_title, page_description), "text/html; charset=utf-8")
                return
            if path.startswith("/api/example/"):
                self.send_example(path.removeprefix("/api/example/"), urlparse(self.path).query)
                return
            if path.startswith("/api/generate/"):
                self.send_generated_dataset(path.removeprefix("/api/generate/"), urlparse(self.path).query)
                return
            if path == "/api/custom-generate":
                self.send_custom_generated_dataset(urlparse(self.path).query)
                return
            if path == "/api/custom-csv":
                self.send_custom_generated_csv(urlparse(self.path).query)
                return
            if path.startswith("/static/"):
                self.send_static(path.removeprefix("/static/"))
                return
            if path.startswith("/api/"):
                self.send_json({"error": "接口不存在"}, HTTPStatus.NOT_FOUND)
                return
            self.send_error(HTTPStatus.NOT_FOUND)
        except ValueError as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def do_POST(self) -> None:
        path = unquote(urlparse(self.path).path)
        if path != "/api/analyze":
            self.send_json({"error": "接口不存在"}, HTTPStatus.NOT_FOUND)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            csv_text = payload.get("csvText", "")
            if not isinstance(csv_text, str):
                raise ValueError("请求中的 csvText 必须是字符串")
            component_weights = parse_component_weights_from_payload(payload)
            rules = parse_rules_from_payload(payload)
            analysis = build_analysis(parse_score_csv(csv_text, component_weights), component_weights, rules)
            self.send_json(analysis)
        except json.JSONDecodeError:
            self.send_json({"error": "请求格式错误"}, HTTPStatus.BAD_REQUEST)
        except UnicodeDecodeError:
            self.send_json({"error": "CSV 文件请保存为 UTF-8 编码"}, HTTPStatus.BAD_REQUEST)
        except ValueError as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def send_static(self, relative_path: str) -> None:
        target = (BASE_DIR / "static" / relative_path).resolve()
        static_root = (BASE_DIR / "static").resolve()
        if static_root not in target.parents or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND)
            return
        content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_example(self, key: str, raw_query: str = "") -> None:
        example = EXAMPLE_DATASETS.get(key)
        if not example:
            self.send_json({"error": "样例数据不存在"}, HTTPStatus.NOT_FOUND)
            return
        target = (EXAMPLE_DIR / example["file"]).resolve()
        if EXAMPLE_DIR.resolve() not in target.parents or not target.is_file():
            self.send_json({"error": "样例文件缺失"}, HTTPStatus.NOT_FOUND)
            return
        try:
            rules = parse_rules_from_query(parse_qs(raw_query))
            students = parse_score_csv(target.read_text(encoding="utf-8-sig"))
            payload = build_analysis(students, rules=rules)
            payload["datasetName"] = example["name"]
            payload["datasetFile"] = example["file"]
            self.send_json(payload)
        except ValueError as exc:
            self.send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)

    def send_generated_dataset(self, size_text: str, raw_query: str = "") -> None:
        try:
            size = int(size_text)
        except ValueError:
            self.send_json({"error": "生成规模必须是数字"}, HTTPStatus.BAD_REQUEST)
            return
        if size not in {1000, 10000}:
            self.send_json({"error": "仅支持生成 1000 或 10000 人演示数据"}, HTTPStatus.BAD_REQUEST)
            return
        rules = parse_rules_from_query(parse_qs(raw_query))
        students = generate_demo_students(size)
        payload = build_analysis(students, rules=rules)
        payload["datasetName"] = f"{size} 人压力演示数据"
        payload["datasetFile"] = f"generated_{size}.csv"
        self.send_json(payload)

    def send_custom_generated_dataset(self, raw_query: str) -> None:
        options = parse_custom_generation_query(raw_query)
        students = generate_custom_students(
            options["size"],
            options["classCount"],
            options["subjects"],
            options["profile"],
            options["componentWeights"],
            options["useComponents"],
        )
        payload = build_analysis(students, options["componentWeights"], options["rules"])
        payload["datasetName"] = f"自定义生成：{payload['summary']['studentCount']}人/{payload['summary']['classCount']}班/{payload['summary']['subjectCount']}科"
        payload["datasetFile"] = "custom_generated.csv"
        self.send_json(payload)

    def send_custom_generated_csv(self, raw_query: str) -> None:
        options = parse_custom_generation_query(raw_query)
        students = generate_custom_students(
            options["size"],
            options["classCount"],
            options["subjects"],
            options["profile"],
            options["componentWeights"],
            options["useComponents"],
        )
        csv_text = students_to_csv(
            students,
            options["subjects"],
            options["componentWeights"] if options["useComponents"] else None,
        )
        data = ("\ufeff" + csv_text).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/csv; charset=utf-8")
        self.send_header("Content-Disposition", 'attachment; filename="custom_generated.csv"')
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_text(self, text: str, content_type: str) -> None:
        data = text.encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, payload: dict, status: HTTPStatus = HTTPStatus.OK) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def students_to_csv(
    students: list[Student],
    subjects: list[str],
    component_weights: dict[str, float] | None = None,
) -> str:
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    if component_weights:
        header = ID_COLUMNS + [
            f"{subject}-{component}"
            for subject in subjects
            for component in component_weights
        ]
        writer.writerow(header)
        for student in students:
            row = [student.student_id, student.name, student.class_name]
            for subject in subjects:
                components = (student.components or {}).get(subject, {})
                row.extend(components.get(component, "") for component in component_weights)
            writer.writerow(row)
    else:
        writer.writerow(ID_COLUMNS + subjects)
        for student in students:
            writer.writerow(
                [student.student_id, student.name, student.class_name]
                + [student.scores.get(subject, "") for subject in subjects]
            )
    return stream.getvalue()

    def log_message(self, format: str, *args) -> None:
        print(f"[访问] {self.address_string()} - {format % args}")


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), ScoreRequestHandler)
    print(f"学生成绩分析与学情预警系统已启动：http://{HOST}:{PORT}")
    print("按 Ctrl+C 停止服务。")
    server.serve_forever()


if __name__ == "__main__":
    main()
