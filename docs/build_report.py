"""生成实验二（第一周：初始版本）实验报告 DOCX。

运行：
    python docs/build_report.py
输出：
    docs/实验二_校园活动报名与管理系统_实验报告.docx
"""
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
FIG = DOCS / "diagrams"
SHOT = DOCS / "screenshots"
OUT = DOCS / "实验二_校园活动报名与管理系统_实验报告.docx"

BODY_FONT = "宋体"
HEAD_FONT = "黑体"
INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x55, 0x5F, 0x6D)


def set_run_font(run, name=BODY_FONT, size=10, bold=False, color=INK):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)


def add_para(doc, text="", size=10, bold=False, align=None, indent=True,
             space_after=2.5, line=1.25, color=INK, font=BODY_FONT):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(space_after)
    paragraph.paragraph_format.line_spacing = line
    if indent:
        paragraph.paragraph_format.first_line_indent = Cm(0.74)
    if align is not None:
        paragraph.alignment = align
    if text:
        run = paragraph.add_run(text)
        set_run_font(run, name=font, size=size, bold=bold, color=color)
    return paragraph


def add_heading(doc, text, level=1):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.keep_with_next = True
    run = paragraph.add_run(text)
    set_run_font(run, name=HEAD_FONT, size=14 if level == 1 else 11.5, bold=True)
    if level == 1:
        pPr = paragraph._p.get_or_add_pPr()
        borders = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:color"), "93A6C4")
        bottom.set(qn("w:space"), "2")
        borders.append(bottom)
        pPr.append(borders)
    return paragraph


def set_cell_background(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def add_table(doc, headers, rows, widths, font_size=8.4, header_bg="DCE6F1"):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    for index, header in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.width = Cm(widths[index])
        set_cell_background(cell, header_bg)
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_before = Pt(1)
        paragraph.paragraph_format.space_after = Pt(1)
        paragraph.paragraph_format.keep_with_next = True
        run = paragraph.add_run(header)
        set_run_font(run, name=HEAD_FONT, size=font_size, bold=True)

    for row in rows:
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cell = cells[index]
            cell.width = Cm(widths[index])
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_before = Pt(1)
            paragraph.paragraph_format.space_after = Pt(1)
            paragraph.paragraph_format.line_spacing = 1.0
            paragraph.paragraph_format.keep_with_next = True
            if index > 0 and len(str(value)) <= 6:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.add_run(str(value))
            set_run_font(run, size=font_size)

    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
    return table


def add_caption(doc, text):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(1)
    paragraph.paragraph_format.space_after = Pt(6)
    run = paragraph.add_run(text)
    set_run_font(run, size=8.8, color=MUTED)


def add_figure(doc, filename, width_cm, caption):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(3)
    paragraph.paragraph_format.space_after = Pt(1)
    image_path = FIG / filename
    if not image_path.exists():
        image_path = SHOT / filename
    paragraph.add_run().add_picture(str(image_path), width=Cm(width_cm))
    add_caption(doc, caption)


def add_page_number(paragraph):
    run = paragraph.add_run()
    set_run_font(run, size=9, color=MUTED)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)


def setup_document():
    document = Document()
    section = document.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.2)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.3)
    section.right_margin = Cm(2.3)
    section.header_distance = Cm(1.2)
    section.footer_distance = Cm(1.1)
    section.different_first_page_header_footer = True

    normal = document.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(10)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)

    header_paragraph = section.header.paragraphs[0]
    header_paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    header_run = header_paragraph.add_run("《软件工程》实验二 · CampusEvent 校园活动报名与管理系统")
    set_run_font(header_run, size=8.5, color=MUTED)

    footer_paragraph = section.footer.paragraphs[0]
    footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    prefix = footer_paragraph.add_run("第 ")
    set_run_font(prefix, size=9, color=MUTED)
    add_page_number(footer_paragraph)
    suffix = footer_paragraph.add_run(" 页")
    set_run_font(suffix, size=9, color=MUTED)

    document.core_properties.title = "实验二：基于设计模式的校园活动报名与管理系统（初始版本）"
    document.core_properties.subject = "《软件工程》课程实验报告"
    document.core_properties.author = "CampusEvent 项目组"
    return document


def build_cover(doc):
    for _ in range(3):
        add_para(doc, "", indent=False)

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("《软件工程》课程")
    set_run_font(run, name=HEAD_FONT, size=20, bold=True)

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(6)
    run = paragraph.add_run("实 验 二  实 验 报 告")
    set_run_font(run, name=HEAD_FONT, size=26, bold=True)

    add_para(doc, "", indent=False)
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("基于设计模式的校园活动报名与管理系统")
    set_run_font(run, name=HEAD_FONT, size=17, bold=True)

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(4)
    run = paragraph.add_run("项目代号 CampusEvent  ·  Flask + SQLite + 策略模式 + 观察者模式")
    set_run_font(run, size=10.5, color=MUTED)

    for _ in range(3):
        add_para(doc, "", indent=False)

    table = doc.add_table(rows=5, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    info = [
        ("课程名称", "软件工程"),
        ("实验名称", "实验二：基于设计模式的校园活动报名与管理系统"),
        ("班级 / 学号", "计算机科学与技术 2024 级　　____________"),
        ("姓名", "____________"),
        ("提交日期", "2026 年 11 月 19 日"),
    ]
    for index, (key, value) in enumerate(info):
        key_cell, value_cell = table.rows[index].cells
        key_cell.width = Cm(3.6)
        value_cell.width = Cm(10.6)
        set_cell_background(key_cell, "EDF2F9")
        key_paragraph = key_cell.paragraphs[0]
        key_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        key_run = key_paragraph.add_run(key)
        set_run_font(key_run, name=HEAD_FONT, size=10, bold=True)
        value_paragraph = value_cell.paragraphs[0]
        value_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        value_run = value_paragraph.add_run(value)
        set_run_font(value_run, size=10)

    add_para(doc, "", indent=False)
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("第一阶段：初始设计与实现（对应实验指导书 3.4 节第 1 周）")
    set_run_font(run, size=9, color=MUTED)

    doc.add_page_break()


def build_section_1(doc):
    add_heading(doc, "一、实验目标与需求范围", 1)
    add_para(
        doc,
        "本阶段对应实验指导书 3.4 节实施计划的第 1 周：阅读初始需求，划分领域对象并绘制初版 UML 类图；"
        "评审设计、明确接口与策略后指导 AI 编码；完成初始功能、自动化测试与版本封存。"
        "目标是建立可运行、可验收的 CampusEvent 初始版本，并形成后续需求变更所依据的设计基线。",
    )
    add_para(
        doc,
        "初始版本覆盖活动管理、活动查看、报名/取消、两类报名策略、审批、状态管理、站内通知与统计八项功能，"
        "全部数据持久化到本地 SQLite。明确不实现用户注册、复杂权限、邮件/短信推送、日历同步与移动端；"
        "本阶段也不实现任何后续变更内容，避免提前引入未评审需求。",
    )

    add_heading(doc, "1.1 初始功能清单", 2)
    add_table(
        doc,
        ["编号", "功能模块", "初始版本要求"],
        [
            ("P2-F01", "活动管理", "管理员创建、编辑、删除活动，设置名称、类别、时间、地点、人数上限与报名方式"),
            ("P2-F02", "活动查看", "学生浏览活动列表与详情，可按名称筛选"),
            ("P2-F03", "报名/取消", "学生报名、取消；禁止同一活动出现重复有效报名"),
            ("P2-F04", "报名策略", "直接报名自动通过；审核型报名进入待审核"),
            ("P2-F05", "审批操作", "管理员批准或拒绝待审核申请，批准时再次检查名额"),
            ("P2-F06", "状态管理", "待审核、已通过、已拒绝、已取消，状态转换符合规则"),
            ("P2-F07", "站内通知", "报名结果与审核结果写入站内消息列表"),
            ("P2-F08", "统计", "按活动查看已通过数、待审核数与剩余名额"),
        ],
        widths=[1.7, 2.5, 11.6],
        font_size=8.2,
    )
    add_caption(doc, "表 1-1  初始版本功能清单（P2-F01—P2-F08）")

    add_heading(doc, "1.2 验收依据", 2)
    add_para(
        doc,
        "以实验指导书 3.5 节的 C1—C10 作为验收用例，另补充策略判定、事件去重与失败留痕、表单校验、权限与页面渲染测试，"
        "共 28 条自动化测试；全部通过后将代码与文档封存为 Git 标签 baseline-v1。",
    )

    add_heading(doc, "1.3 非功能性约束", 2)
    add_para(
        doc,
        "（1）单机单用户演示：不要求登录注册、云部署与互联网环境，使用固定演示账号区分角色；"
        "（2）数据规模：正常使用规模（约 200 个活动与报名记录）下页面操作流畅，列表查询不出现明显卡顿；"
        "（3）可用性：界面与提示均为中文，错误输入不应导致应用崩溃，删除等破坏性操作需要二次确认；"
        "（4）可交付性：提供 requirements.txt、README 与可复现测试，README 覆盖从零初始化、启动与测试步骤。",
    )


def build_section_2(doc):
    add_heading(doc, "二、需求分析与领域建模", 1)
    add_heading(doc, "2.1 角色与用例", 2)
    add_para(
        doc,
        "系统有两个参与者：学生与管理员，使用固定演示账号登录。学生浏览活动、报名、取消并查看站内消息；"
        "管理员维护活动并审批报名。报名用例内部包含活动开放校验、重复有效报名校验和策略判定；"
        "审批用例包含批准与拒绝，批准前统一复查剩余名额。",
    )
    add_figure(doc, "report_use_case.png", 14.0, "图 2-1  CampusEvent 系统用例图")
    add_para(
        doc,
        "用例说明（报名）：前置条件为活动存在、未下架且未开始；基本流程为校验重复报名→按活动策略判定→写入报名记录"
        "→发布报名事件→写入站内消息；异常流程包括名额已满、重复提交与活动已开始。用例说明（审批）：前置条件为报名"
        "处于待审核；批准时校验剩余名额，成功后更新状态并通知学生，满员时批准失败且不改变原状态。",
    )

    add_heading(doc, "2.2 领域模型与职责边界", 2)
    add_figure(doc, "report_class_domain.png", 12.8, "图 2-2  领域模型类图")
    add_para(
        doc,
        "关联关系上，Student 与 Registration、Activity 与 Registration 均为 1:N；Message 通过 student_id 与 activity_id "
        "关联通知对象与来源活动。多重性约束避免了“一个报名记录对应多个学生”等语义错误。",
    )
    add_table(
        doc,
        ["类", "核心职责", "刻意不负责"],
        [
            ("Account", "登录账号、密码摘要、角色判定", "学生业务属性"),
            ("Student", "学生身份（学号、姓名）", "认证与密码"),
            ("Activity", "活动信息、容量、报名策略类型、开放状态", "报名状态流转"),
            ("Registration", "某学生对某活动的报名记录与状态", "判定能否报名、写通知"),
            ("Message", "站内消息、已读状态、幂等键", "决定何时通知"),
        ],
        widths=[2.4, 8.4, 5.0],
        font_size=8.2,
    )
    add_caption(doc, "表 2-1  领域类职责划分")
    add_para(
        doc,
        "将 Account 与 Student 分离，使认证关注点不进入领域模型；Registration 既是“学生参与活动”的关联实体，"
        "也是报名状态的载体；Message 只负责存储通知结果，通知时机由领域事件决定。这样划分后，报名服务不需要了解"
        "登录方式，通知实现也可以独立替换。",
    )


def build_section_3(doc):
    add_heading(doc, "三、软件设计", 1)
    add_heading(doc, "3.1 策略模式：可替换的报名规则", 2)
    add_para(
        doc,
        "报名规则随活动类型变化。系统定义稳定的抽象 RegistrationPolicy，暴露 decide(context)、can_cancel(status) 与 "
        "can_approve(status)；DirectRegistrationPolicy 在名额充足时直接通过，ReviewRegistrationPolicy 一律进入待审核。"
        "服务层通过 POLICY_REGISTRY 获取策略，主流程不出现活动类型判断。",
    )
    add_figure(doc, "report_class_patterns.png", 14.6, "图 3-1  服务与设计模式类图（baseline-v1）")
    add_para(
        doc,
        "名额检查的位置是有意的分工：直接报名的名额属于“准入条件”，由策略在 decide() 中判断；审核型报名的名额属于"
        "“审批约束”，由 RegistrationService.approve() 统一复查。这样批准/拒绝的公共约束不会散落到各策略中，"
        "后续新增策略也不会绕过审批名额检查。",
    )

    add_heading(doc, "3.2 观察者模式：报名业务与通知解耦", 2)
    add_para(
        doc,
        "系统定义四类领域事件（提交、批准、拒绝、取消），业务服务在事务提交后发布事件，EventBus 按事件类型依次调用"
        "订阅者。NotificationObserver 生成通知文案并写入 Message；Message.dedup_key 唯一约束保证同一事件只通知一次。",
    )
    add_para(
        doc,
        "设计上有三点约定：事件载荷只携带 registration_id、activity_id、student_id 与 status，订阅者按需查询活动详情，"
        "避免事件对象膨胀；每个订阅者独立提交事务，通知失败不进入报名事务；去重键由“事件名 + 报名 ID”组成，"
        "同一事件重放不会产生第二条消息。",
    )
    add_figure(doc, "report_seq_direct.png", 14.4, "图 3-2  直接报名时序图")
    add_para(
        doc,
        "通知失败的处理是设计重点：报名事务先提交，通知观察者再独立提交；观察者异常被事件总线捕获并写入 event_failure 表"
        "（事件名、报名 ID、错误信息），既不会让合法报名被回滚“无声消失”，也不会静默吞掉通知失败。",
    )

    add_heading(doc, "3.3 SOLID 与设计取舍", 2)
    add_table(
        doc,
        ["原则", "在本系统中的体现"],
        [
            ("单一职责", "活动管理、报名编排、统计、通知、事件分发分别由独立类承担"),
            ("开闭原则", "新增报名类型只需新增策略子类并注册；报名主流程不变"),
            ("里氏替换", "两种策略实现同一接口，可在服务中互换而不改变调用方"),
            ("接口隔离", "策略接口只暴露报名判定与状态约束，不混入持久化与通知"),
            ("依赖倒置", "RegistrationService 依赖 RegistrationPolicy 抽象与 EventBus，而非具体通知实现"),
        ],
        widths=[2.6, 13.0],
        font_size=8.2,
    )
    add_caption(doc, "表 3-1  SOLID 原则对照")
    add_para(
        doc,
        "代价与风险：事件总线增加了调用链的间接性，排查问题需沿事件追踪；同步通知与 SQLite 写锁在并发场景下可能成为瓶颈；"
        "软删除要求所有查询显式过滤 is_deleted。这些取舍已写入设计说明，并在第六节说明影响。",
    )


def build_section_4(doc):
    add_heading(doc, "四、实施过程", 1)
    add_heading(doc, "4.1 环境与版本管理", 2)
    add_table(
        doc,
        ["项目", "选型"],
        [
            ("操作系统 / Python", "Windows 11 / Python 3.13.9"),
            ("Web 与 ORM", "Flask 3.1.3、Flask-SQLAlchemy 3.1.1、SQLAlchemy 2.0.43"),
            ("数据库", "SQLite（data/campus_event.db，单机持久化）"),
            ("测试", "pytest 8.4.2，28 条自动化用例"),
            ("版本管理", "Git，标签 baseline-v1（初始验收版本）"),
        ],
        widths=[3.4, 12.2],
        font_size=8.2,
    )
    add_caption(doc, "表 4-1  开发与测试环境")

    add_heading(doc, "4.2 迭代过程与 AI 协作", 2)
    add_para(
        doc,
        "按“领域模型→策略实现→事件与通知→页面→测试”的顺序迭代。AI 负责代码生成、测试编写与文档草稿；"
        "学生负责设计评审、关键决策与验收，所有 AI 产出都必须通过实际运行与测试确认后才能保留。",
    )
    add_table(
        doc,
        ["AI 任务与关键指令", "AI 产出与问题", "人工判断与验证"],
        [
            ("实现报名流程与通知，要求可测试", "初版将活动类型判断写成服务内 if/else", "否决类型分支，要求策略接口，服务只依赖抽象"),
            ("说明通知失败是否影响报名", "初版把通知与报名放在同一事务，失败回滚报名", "改为业务先提交、事件后发布、失败写 event_failure"),
            ("补齐活动表单校验与删除策略", "初版删除活动为物理删除，历史报名丢失", "改为软删除，列表显式过滤并保留历史"),
            ("执行 C1—C10 与回归", "首次运行 init_db.py 因 data 目录不存在失败", "应用工厂自动创建目录，重跑 28 条测试全部通过"),
        ],
        widths=[4.6, 5.8, 5.2],
        font_size=8.0,
    )
    add_caption(doc, "表 4-2  AI 协作与人工判断（摘自 AI_DEV_LOG.md）")

    add_heading(doc, "4.3 运行界面", 2)
    add_figure(doc, "02_activities_student.png", 10.4, "图 4-1  学生端活动列表（含名额与报名方式）")
    add_para(
        doc,
        "活动详情页展示名额统计与“我的报名”状态，管理员在同一页面看到待审核列表并执行批准/拒绝；"
        "站内消息页展示报名与审核结果，未读消息在导航中计数。完整截图见 docs/screenshots/。",
    )


def build_section_5(doc):
    add_heading(doc, "五、测试与验收", 1)
    add_heading(doc, "5.1 测试方法", 2)
    add_para(
        doc,
        "测试使用 pytest 与独立的临时 SQLite 数据库，不污染演示数据；验收用例通过 Flask 测试客户端以真实 HTTP 会话执行，"
        "覆盖登录、表单提交、审批与页面跳转。原始输出保存在 docs/evidence/pytest-baseline-v1.txt，可随时用 pytest 复现。",
    )
    add_table(
        doc,
        ["测试文件", "用例数", "覆盖内容"],
        [
            ("test_acceptance.py", "10", "C1—C10 端到端验收"),
            ("test_policy.py", "5", "策略判定、未知策略、状态约束"),
            ("test_events.py", "2", "通知幂等、订阅者失败留痕"),
            ("test_activity.py", "6", "表单校验、编辑、软删除、404"),
            ("test_pages.py", "5", "登录跳转、角色权限、页面渲染"),
        ],
        widths=[4.6, 2.0, 9.0],
    )
    add_caption(doc, "表 5-1  自动化测试构成（28 条全部通过）")

    add_heading(doc, "5.2 C1—C10 验收结果", 2)
    add_table(
        doc,
        ["用例", "场景", "结果", "对应测试"],
        [
            ("C1", "管理员创建直接报名活动（容量 2）", "通过", "test_C1_*"),
            ("C2", "学生报名直接报名活动自动通过并通知", "通过", "test_C2_*"),
            ("C3", "重复报名被拒绝", "通过", "test_C3_*"),
            ("C4", "名额满后再次报名失败", "通过", "test_C4_*"),
            ("C5", "审核型报名进入待审核", "通过", "test_C5_*"),
            ("C6", "管理员批准并生成通知", "通过", "test_C6_*"),
            ("C7", "管理员拒绝并生成通知", "通过", "test_C7_*"),
            ("C8", "批准时名额已满则失败", "通过", "test_C8_*"),
            ("C9", "取消待审核/已通过报名，统计同步", "通过", "test_C9_*"),
            ("C10", "重启后数据保持一致", "通过", "test_C10_*"),
        ],
        widths=[1.2, 8.4, 1.4, 4.6],
        font_size=8.0,
    )
    add_caption(doc, "表 5-2  初始版本验收用例执行结果（28 passed / 0 failed）")
    add_para(
        doc,
        "边界与异常同样纳入测试：空名称、非法容量、过去时间被拒绝；满员报名与满员审批失败；重复报名不会产生脏数据；"
        "取消后重新报名允许再次申请；非本人报名不可取消；管理员页面学生不可访问。测试断言均基于数据库实际状态与页面反馈，"
        "而非仅检查 HTTP 200。",
    )


def build_section_6(doc):
    add_heading(doc, "六、本周总结与下一阶段", 1)
    add_heading(doc, "6.1 第 1 周里程碑对照", 2)
    add_table(
        doc,
        ["计划任务", "交付物", "状态"],
        [
            ("阅读初始 SRS；划分领域对象；绘制初版 UML 类图", "设计方案 V1：用例图、领域类图、服务/模式类图", "完成"),
            ("评审设计；明确接口与策略；指导 AI 编码", "已评审类图、策略接口、事件与通知接口", "完成"),
            ("完成初始功能、自动测试和版本封存", "可运行系统、28 条测试、Git 标签 baseline-v1", "完成"),
        ],
        widths=[7.6, 7.4, 1.6],
        font_size=8.2,
    )
    add_caption(doc, "表 6-1  第 1 周里程碑完成情况")

    add_heading(doc, "6.2 实际问题与处理", 2)
    add_para(
        doc,
        "问题一：首次运行 scripts/init_db.py 报“unable to open database file”，原因是 SQLite 不会自动创建 data/ 父目录。"
        "处理：应用工厂在初始化前检查 SQLite URI 并创建父目录，README 补充初始化顺序；该问题由实际运行暴露。",
    )
    add_para(
        doc,
        "问题二：初版把通知写入与报名放在同一事务，通知异常会导致已合法提交的报名被回滚。处理：改为业务事务先提交、"
        "事件后发布，观察者独立提交并把失败写入 event_failure，同时用 dedup_key 防止重复通知，对应需求附录 B.2 第 6 条。",
    )
    add_para(
        doc,
        "问题三：初版活动删除为物理删除，历史报名会随外键丢失。处理：改为软删除（is_deleted），列表与详情显式过滤，"
        "保留报名与消息历史，满足可追溯要求。",
    )

    add_heading(doc, "6.3 局限与下一阶段计划", 2)
    add_para(
        doc,
        "当前局限：SQLite 单文件写锁，未实现行级锁或分布式事务；站内通知为同步写入，未引入消息队列与重试；演示账号与"
        "统一密码仅用于课程验收；活动筛选目前只支持名称/类别/报名方式，未实现组合条件的高级检索。这些限制已记录在 "
        "README 与设计说明中，不影响初始版本验收。",
    )
    add_para(
        doc,
        "下一阶段（第 2 周）：等待教师发布需求变更单后，先提交变更影响分析（受影响类与接口、风险、预计修改范围与新增测试），"
        "再从 baseline-v1 创建分支实现，保留关键 Git 差异与 AI 交互记录，运行全部初始用例与变更新增用例，最后用新增类数、"
        "修改的核心业务类数、回归失败数与修改时长等客观数据评价可维护性。",
    )


def build_section_7(doc):
    add_heading(doc, "七、附录", 1)
    add_heading(doc, "7.1 运行与测试", 2)
    add_para(
        doc,
        "在项目根目录执行：pip install -r requirements.txt → python scripts/init_db.py --reset → python run.py，"
        "浏览器访问 http://127.0.0.1:5000；测试执行 pytest。演示账号：管理员 admin / 123456；"
        "学生 s2024001—s2024004 / 123456。",
    )
    add_heading(doc, "7.2 交付物与版本", 2)
    add_table(
        doc,
        ["交付物", "位置 / 说明"],
        [
            ("源代码", "app/（领域层、服务层、视图与模板）、scripts/、tests/"),
            ("设计文档", "docs/设计说明.md（用例、类图、时序图、SOLID 与取舍）"),
            ("测试证据", "docs/evidence/pytest-baseline-v1.txt（28 passed）"),
            ("Git 版本", "标签 baseline-v1；提交包含代码、测试、文档与报告"),
            ("AI 过程记录", "AI_DEV_LOG.md（关键提示词、AI 产出、人工判断）"),
        ],
        widths=[3.2, 12.4],
        font_size=8.2,
    )
    add_caption(doc, "表 7-1  交付物清单")
    add_para(
        doc,
        "报告中的测试数据、缺陷与修改记录均来自实际运行与 Git 提交，未虚构通过率或截图；逐条结果可通过 README 中的命令复现。",
    )


def main():
    document = setup_document()
    build_cover(document)
    build_section_1(document)
    build_section_2(document)
    build_section_3(document)
    build_section_4(document)
    build_section_5(document)
    build_section_6(document)
    build_section_7(document)
    document.save(str(OUT))
    print("saved", OUT)


if __name__ == "__main__":
    main()

