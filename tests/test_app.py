import json
import threading
import unittest
import urllib.request
import urllib.parse
import urllib.error
from http.server import ThreadingHTTPServer
from pathlib import Path

from app import ScoreRequestHandler, build_analysis, load_default_students, parse_score_csv


class ScoreAnalysisTest(unittest.TestCase):
    def test_default_analysis_contains_course_showcase_features(self):
        analysis = build_analysis(load_default_students())

        self.assertEqual(analysis["summary"]["studentCount"], 18)
        self.assertEqual(analysis["summary"]["classCount"], 3)
        self.assertIn("distribution", analysis)
        self.assertIn("teacherActions", analysis)
        self.assertIn("profiles", analysis)
        self.assertIn("honorRoll", analysis)
        self.assertIn("improvementTargets", analysis)
        self.assertIn("subjectInsights", analysis)
        self.assertIn("classDiagnostics", analysis)
        self.assertIn("subjectDiagnostics", analysis)
        self.assertIn("innovationLab", analysis)
        self.assertIn("learningTiers", analysis)
        self.assertIn("weeklyIntervention", analysis)
        self.assertIn("reportSections", analysis)
        self.assertIn("chartData", analysis)
        self.assertGreaterEqual(len(analysis["teacherActions"]), 3)
        self.assertEqual(len(analysis["honorRoll"]), 5)
        self.assertGreaterEqual(len(analysis["improvementTargets"]), 1)
        self.assertEqual(len(analysis["subjectInsights"]), 5)
        self.assertEqual(len(analysis["classDiagnostics"]), 3)
        self.assertEqual(len(analysis["subjectDiagnostics"]), 5)
        self.assertIn("healthScore", analysis["innovationLab"])
        self.assertIn("targetSimulation", analysis["innovationLab"])
        self.assertIn("anomalies", analysis["innovationLab"])
        self.assertEqual(len(analysis["innovationLab"]["targetSimulation"]), 3)
        self.assertEqual(len(analysis["learningTiers"]), 3)
        self.assertEqual(
            sum(item["studentCount"] for item in analysis["learningTiers"]),
            analysis["summary"]["studentCount"],
        )
        self.assertEqual(len(analysis["weeklyIntervention"]), 6)
        self.assertGreaterEqual(len(analysis["reportSections"]), 6)
        self.assertIn("智能洞察", [section["title"] for section in analysis["reportSections"]])
        self.assertIn("subjectAverage", analysis["chartData"])
        self.assertIn("riskPie", analysis["chartData"])
        for chart_key in [
            "subjectRange",
            "subjectQuality",
            "subjectBox",
            "subjectScatter",
            "classQuality",
            "classSubjectHeatmap",
            "classScatter",
            "topBottomStudents",
            "overallGauge",
        ]:
            self.assertIn(chart_key, analysis["chartData"])
        self.assertTrue(any(profile["riskLevel"] == "high" for profile in analysis["profiles"]))

    def test_csv_validation_rejects_invalid_score(self):
        csv_text = "学号,姓名,班级,语文,数学,英语,物理,化学\n1,测试,一班,101,80,80,80,80"

        with self.assertRaises(ValueError):
            parse_score_csv(csv_text)

    def test_all_valid_example_csv_files_can_be_analyzed(self):
        examples = [
            "balanced_demo.csv",
            "risk_heavy.csv",
            "class_gap.csv",
            "excellent_demo.csv",
            "small_edge.csv",
            "partial_subject_weak.csv",
            "polarized_scores.csv",
            "single_class.csv",
            "many_classes.csv",
            "low_pass_rate.csv",
            "university_courses.csv",
            "university_components.csv",
        ]

        for filename in examples:
            with self.subTest(filename=filename):
                csv_text = Path("data/examples", filename).read_text(encoding="utf-8-sig")
                analysis = build_analysis(parse_score_csv(csv_text))
                self.assertGreaterEqual(analysis["summary"]["studentCount"], 1)
                self.assertGreaterEqual(len(analysis["subjects"]), 1)
                self.assertEqual(len(analysis["subjectInsights"]), len(analysis["subjectNames"]))
                self.assertGreaterEqual(len(analysis["honorRoll"]), 1)

    def test_university_course_columns_are_supported(self):
        csv_text = Path("data/examples/university_courses.csv").read_text(encoding="utf-8-sig")
        analysis = build_analysis(parse_score_csv(csv_text))

        self.assertIn("高等数学", analysis["subjectNames"])
        self.assertIn("线性代数", analysis["subjectNames"])
        self.assertIn("概率论与数理统计", analysis["subjectNames"])
        self.assertEqual(analysis["summary"]["subjectCount"], 5)
        self.assertFalse(analysis["scoreComponentInfo"]["enabled"])

    def test_component_score_columns_are_weighted_into_final_scores(self):
        csv_text = Path("data/examples/university_components.csv").read_text(encoding="utf-8-sig")
        students = parse_score_csv(csv_text)
        analysis = build_analysis(students)

        self.assertEqual(students[0].scores["高等数学"], 91.2)
        self.assertTrue(analysis["scoreComponentInfo"]["enabled"])
        self.assertEqual(analysis["scoreComponentInfo"]["weights"]["期末考"], "40%")
        self.assertIn("成绩构成", [section["title"] for section in analysis["reportSections"]])

    def test_custom_component_weights_are_supported(self):
        csv_text = (
            "学号,姓名,班级,高等数学-实验分,高等数学-小测,高等数学-期末考\n"
            "1,测试学生,软件1班,80,90,100\n"
        )
        weights = {"实验分": 0.3, "小测": 0.2, "期末考": 0.5}
        students = parse_score_csv(csv_text, weights)
        analysis = build_analysis(students, weights)

        self.assertEqual(students[0].scores["高等数学"], 92.0)
        self.assertTrue(analysis["scoreComponentInfo"]["enabled"])
        self.assertEqual(analysis["scoreComponentInfo"]["weights"]["实验分"], "30%")

    def test_custom_rules_change_risk_detection(self):
        students = load_default_students()
        default_analysis = build_analysis(students)
        strict_analysis = build_analysis(
            students,
            rules={
                "passLine": 70,
                "watchLine": 85,
                "excellentLine": 95,
                "highRiskAverage": 80,
                "imbalanceLine": 15,
            },
        )

        self.assertGreaterEqual(strict_analysis["summary"]["riskCount"], default_analysis["summary"]["riskCount"])
        self.assertEqual(strict_analysis["rules"]["watchLine"], 85.0)

    def test_invalid_example_csv_files_are_rejected(self):
        examples = [
            "invalid_missing_column.csv",
            "invalid_score_range.csv",
            "invalid_non_numeric.csv",
        ]

        for filename in examples:
            with self.subTest(filename=filename):
                csv_text = Path("data/examples", filename).read_text(encoding="utf-8-sig")
                with self.assertRaises(ValueError):
                    parse_score_csv(csv_text)


class HttpWorkflowTest(unittest.TestCase):
    def test_all_workspace_pages_are_available(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), ScoreRequestHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        port = server.server_address[1]
        pages = {
            "/": ("overview", "总览"),
            "/charts": ("charts", "图表分析"),
            "/diagnostics": ("diagnostics", "班级与科目诊断"),
            "/students": ("students", "学生与预警"),
            "/history": ("history", "历史对比"),
            "/documents": ("documents", "文档问答"),
            "/reports": ("reports", "报告中心"),
            "/settings": ("settings", "设置与帮助"),
            "/about": ("about", "项目说明"),
        }
        try:
            for path, (page_id, title) in pages.items():
                with self.subTest(path=path):
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}") as response:
                        html = response.read().decode("utf-8")
                        self.assertEqual(response.status, 200)
                        self.assertIn(f'data-page="{page_id}"', html)
                        self.assertIn(f"<title>{title} · EduInsight 学情诊断工作台</title>", html)
                        self.assertNotIn("__PAGE_", html)
        finally:
            server.shutdown()
            server.server_close()

    def test_home_and_analyze_api(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), ScoreRequestHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        port = server.server_address[1]
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/") as response:
                html = response.read().decode("utf-8")
                self.assertEqual(response.status, 200)
                self.assertIn("EduInsight 学情诊断工作台", html)
                self.assertIn("班级诊断中心", html)
                self.assertIn("报告中心", html)
                self.assertIn("演示场景", html)
                self.assertIn("复制报告", html)
                self.assertIn("一键演示", html)
                self.assertIn("看重点学生", html)
                self.assertIn("拿到报告", html)
                self.assertIn("图表中心", html)
                self.assertIn("柱状图", html)
                self.assertIn("饼图", html)
                self.assertIn("热力图", html)
                self.assertIn("箱线图", html)
                self.assertIn("气泡图", html)
                self.assertIn("瀑布图", html)
                self.assertIn("大学课程", html)
                self.assertIn("过程性成绩", html)
                self.assertIn("新手引导", html)
                self.assertIn("配置中心", html)
                self.assertIn("自定义生成数据", html)
                self.assertIn("界面设置", html)
                self.assertIn("界面语言", html)
                self.assertIn("English", html)
                self.assertIn("路演加分展示", html)
                self.assertIn("实用性", html)
                self.assertIn("智能洞察实验室", html)
                self.assertIn("分层教学与 7 天干预中心", html)
                self.assertIn("隐私保护导出", html)
                self.assertIn("现场表现", html)
                self.assertIn("主题颜色", html)
                self.assertIn("显示模块", html)
                self.assertIn("分析规则", html)
                self.assertIn("按规则重算", html)
                self.assertIn("历史记录中心", html)
                self.assertIn("保存当前分析", html)
                self.assertIn("文档问答中心", html)
                self.assertIn("文档上传", html)
                self.assertIn("文本切分", html)
                self.assertIn("引用来源", html)
                self.assertIn("登录与权限设计", html)
                self.assertIn("云部署方案", html)

            with open("data/sample_scores.csv", encoding="utf-8-sig") as file:
                csv_text = file.read()
            request = urllib.request.Request(
                f"http://127.0.0.1:{port}/api/analyze",
                data=json.dumps({"csvText": csv_text}, ensure_ascii=False).encode("utf-8"),
                headers={"Content-Type": "application/json; charset=utf-8"},
                method="POST",
            )
            with urllib.request.urlopen(request) as response:
                payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertEqual(payload["summary"]["studentCount"], 18)

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/example/risk") as response:
                payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertEqual(payload["datasetFile"], "risk_heavy.csv")
                self.assertGreater(payload["summary"]["riskCount"], 10)

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/example/partial") as response:
                payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertEqual(payload["datasetFile"], "partial_subject_weak.csv")

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/example/university_components") as response:
                payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertEqual(payload["datasetFile"], "university_components.csv")
                self.assertTrue(payload["scoreComponentInfo"]["enabled"])

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/generate/1000") as response:
                payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertEqual(payload["summary"]["studentCount"], 1000)
                self.assertEqual(payload["scale"]["returnedStudents"], 500)

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/generate/10000") as response:
                payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertEqual(payload["summary"]["studentCount"], 10000)
                self.assertEqual(payload["scale"]["returnedStudents"], 500)
                self.assertTrue(payload["scale"]["isLargeDataset"])

            query = urllib.parse.urlencode(
                {
                    "size": "120",
                    "classes": "5",
                    "subjects": "高等数学,线性代数,数据结构,操作系统",
                    "profile": "gap",
                }
            )
            custom_url = f"http://127.0.0.1:{port}/api/custom-generate?{query}"
            with urllib.request.urlopen(custom_url) as response:
                payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertEqual(payload["summary"]["studentCount"], 120)
                self.assertEqual(payload["summary"]["classCount"], 5)
                self.assertEqual(payload["summary"]["subjectCount"], 4)
                self.assertIn("classPassRate", payload["chartData"])
                self.assertIn("subjectExcellentRate", payload["chartData"])

            component_query = urllib.parse.urlencode(
                {
                    "size": "30",
                    "classes": "3",
                    "subjects": "高等数学,线性代数",
                    "profile": "balanced",
                    "componentMode": "component",
                    "components": "实验分:30,小测:20,期末考:50",
                }
            )
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/custom-generate?{component_query}") as response:
                payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertTrue(payload["scoreComponentInfo"]["enabled"])
                self.assertEqual(payload["scoreComponentInfo"]["weights"]["实验分"], "30%")

            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/custom-csv?{query}") as response:
                text = response.read().decode("utf-8-sig")
                self.assertEqual(response.status, 200)
                self.assertIn("学号,姓名,班级", text)
                self.assertIn("高等数学", text)

            strict_query = urllib.parse.urlencode(
                {
                    "passLine": "70",
                    "watchLine": "85",
                    "excellentLine": "95",
                    "highRiskAverage": "80",
                    "imbalanceLine": "15",
                }
            )
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/example/risk?{strict_query}") as response:
                payload = json.loads(response.read().decode("utf-8"))
                self.assertEqual(response.status, 200)
                self.assertEqual(payload["rules"]["watchLine"], 85.0)
        finally:
            server.shutdown()
            server.server_close()

    def test_invalid_http_inputs_return_structured_errors(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), ScoreRequestHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base_url = f"http://127.0.0.1:{server.server_address[1]}"
        try:
            cases = [
                ("/api/custom-generate?size=0&classes=1&subjects=数学", 400),
                ("/api/custom-generate?size=10&classes=0&subjects=数学", 400),
                ("/api/custom-generate?size=2&classes=3&subjects=数学", 400),
                ("/api/custom-generate?size=10&classes=2&subjects=数学,数学", 400),
                (
                    "/api/custom-generate?size=10&classes=2&subjects=数学&componentMode=component&components=平时分:20,期末考:70",
                    400,
                ),
                ("/api/example/risk?passLine=80&watchLine=70&excellentLine=90", 400),
                ("/api/not-found", 404),
            ]
            for path, expected_status in cases:
                with self.subTest(path=path):
                    with self.assertRaises(urllib.error.HTTPError) as context:
                        urllib.request.urlopen(base_url + urllib.parse.quote(path, safe="/?=&,:"))
                    self.assertEqual(context.exception.code, expected_status)
                    payload = json.loads(context.exception.read().decode("utf-8"))
                    self.assertIn("error", payload)

            malformed = urllib.request.Request(
                base_url + "/api/analyze",
                data=b"{bad json",
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with self.assertRaises(urllib.error.HTTPError) as context:
                urllib.request.urlopen(malformed)
            self.assertEqual(context.exception.code, 400)
            payload = json.loads(context.exception.read().decode("utf-8"))
            self.assertEqual(payload["error"], "请求格式错误")
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
