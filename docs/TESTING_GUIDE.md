# 测试指南

这份文档用于项目验收前自测，也可以在老师问“你们怎么测试的”时作为回答依据。

## 一、打开项目

打开文件夹：

```text
E:\xmu\大一小学期\程序设计实践Azjs\项目2
```

确认能看到：

```text
app.py
run_demo.bat
data
docs
static
templates
tests
```

正常情况：文件齐全。  
出 bug 情况：缺少 `app.py` 或 `static`、`templates`，说明项目不完整。

## 二、启动测试

双击：

```text
run_demo.bat
```

或在终端运行：

```bash
python app.py
```

浏览器打开：

```text
http://127.0.0.1:5000/
```

正常情况：出现 EduInsight 学情诊断工作台。  
出 bug 情况：页面打不开，说明服务没有启动或端口被占用。

## 三、默认页面测试

打开首页后检查：

1. 顶部有项目标题。
2. 指标卡片有学生人数、班级数、科目数、总体均分。
3. 图表中心有图表。
4. 班级诊断、科目诊断、学生画像、预警中心、报告中心都有内容。

正常情况：页面不是空白，图表和表格都有内容。  
出 bug 情况：图表空白、按钮无反应、页面只有文字没有样式。

## 四、多页面导航测试

依次点击顶部导航，确认地址分别变为：

```text
/
/charts
/diagnostics
/students
/history
/documents
/reports
/settings
/about
```

正常情况：每个页面只显示对应功能，当前导航有白色高亮；切换页面后当前数据集名称和分析结果保持不变。  
出 bug 情况：页面仍显示所有模块、导航跳转到 404、切页后数据恢复成默认样例，或图表首次进入时空白。

## 五、图表测试

在图表中心依次测试：

### 1. 图表类型

点击：

```text
柱状图、条形图、折线图、面积图、饼图、环形图、雷达图、分组柱状图、堆叠柱状图、热力图、散点图、气泡图、仪表盘、箱线图、瀑布图、棒棒糖图
```

正常情况：图表会变化，页面不报错。  
出 bug 情况：点击后图表消失、页面卡死或按钮不响应。

### 2. 分析维度

点击：

```text
科目均分、科目质量、科目箱线、班级质量、班科热力、班级气泡、风险结构、头尾对比、总体仪表
```

正常情况：图表和右侧说明会更新。  
出 bug 情况：维度切换后数据不变或出现空白。

## 六、上传正常样例

点击“上传 CSV”，选择以下文件逐个测试：

```text
data\examples\balanced_demo.csv
data\examples\risk_heavy.csv
data\examples\class_gap.csv
data\examples\excellent_demo.csv
data\examples\university_courses.csv
data\examples\university_components.csv
```

正常情况：

- `balanced_demo.csv`：整体较均衡。
- `risk_heavy.csv`：风险人数增多。
- `class_gap.csv`：班级差距明显。
- `excellent_demo.csv`：优秀率提升。
- `university_courses.csv`：科目变成大学课程。
- `university_components.csv`：出现过程性成绩提示。

出 bug 情况：

- 上传后没有变化。
- 弹出错误但文件本来是正常样例。
- 中文乱码。

## 七、上传错误样例

上传：

```text
data\examples\invalid_score_range.csv
data\examples\invalid_non_numeric.csv
data\examples\invalid_missing_column.csv
```

正常情况：页面弹出错误提示。  
注意：错误样例弹出错误不是 bug，而是正常运行。

出 bug 情况：错误样例被系统正常分析，说明校验失效。

## 八、大规模数据测试

点击页面上的：

```text
生成1000人
生成10000人
```

正常情况：

- 学生人数变成 1000 或 10000。
- 总览、图表、诊断仍能显示。
- 页面可能短暂加载，但不应崩溃。

出 bug 情况：

- 页面长时间无响应。
- 浏览器崩溃。
- 后端报错。

## 九、导出测试

### 1. 导出报告

点击报告中心的导出按钮。

正常情况：下载 Markdown 报告，文件能打开，内容包含数据概况、班级分析、科目分析、重点学生和建议。

### 2. 导出 CSV

选择 CSV 导出。

正常情况：下载的 CSV 用 Excel 打开中文不乱码。

出 bug 情况：文件不能下载、文件内容为空、Excel 打开乱码。

## 十、历史记录测试

操作：

1. 分析默认数据。
2. 点击保存当前分析。
3. 切换风险样例。
4. 再保存当前分析。
5. 在历史中心选择两条记录进行对比。

正常情况：对比区域显示总体均分、风险人数、科目变化和班级变化。  
出 bug 情况：保存后列表为空，或者对比没有内容。

## 十一、自动化测试

在项目根目录运行：

```bash
python -m unittest discover -s tests
```

正常情况：

```text
Ran 11 tests
OK
```

再运行：

```bash
node --check static\app.js
python -m py_compile app.py tests\test_app.py
```

正常情况：没有输出错误。

## 十二、最终验收标准

项目可以认为测试通过，需要满足：

1. `python app.py` 能启动。
2. 首页能打开且不空白。
3. 正常 CSV 能分析。
4. 错误 CSV 能报错。
5. 图表可以切换。
6. 学生画像和预警中心有内容。
7. 报告可以导出。
8. 隐私保护导出后，姓名和学号已脱敏。
9. 图表连续切换不会空白或报错。
10. 自动化测试通过。
