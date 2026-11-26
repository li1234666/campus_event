"""生成 CR-01 / CR-02 需求变更实施与分析报告 DOCX。

运行：python docs/build_change_report.py
输出：docs/实验二_需求变更_CR-01_CR-02_报告.docx
"""
import sys
from pathlib import Path

from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

DOCS = Path(__file__).resolve().parent
sys.path.insert(0, str(DOCS))

import build_report as base  # noqa: E402

OUT = DOCS / "实验二_需求变更_CR-01_CR-02_报告.docx"


def build_cover(doc):
    for _ in range(3):
        base.add_para(doc, "", indent=False)

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("《软件工程》课程")
    base.set_run_font(run, name=base.HEAD_FONT, size=20, bold=True)

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(6)
    run = paragraph.add_run("实验二  需求变更实施与分析报告")
    base.set_run_font(run, name=base.HEAD_FONT, size=23, bold=True)

    base.add_para(doc, "", indent=False)
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("CR-01 年级限定报名  ·  CR-02 模拟邮件通知")
    base.set_run_font(run, name=base.HEAD_FONT, size=15, bold=True)

    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(4)
    run = paragraph.add_run("项目代号 CampusEvent  ·  版本 change-v2")
    base.set_run_font(run, size=10.5, color=base.MUTED)

    for _ in range(3):
        base.add_para(doc, "", indent=False)

    table = doc.add_table(rows=5, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    info = [
        ("课程名称", "软件工程"),
        ("实验名称", "实验二：基于设计模式的校园活动报名与管理系统"),
        ("班级 / 学号", "计科一班　242806010114"),
        ("姓名", "李承文"),
        ("提交日期", "2026 年 11 月 26 日"),
    ]
    for index, (key, value) in enumerate(info):
        key_cell, value_cell = table.rows[index].cells
        key_cell.width = Cm(3.6)
        value_cell.width = Cm(10.6)
        base.set_cell_background(key_cell, "EDF2F9")
        key_paragraph = key_cell.paragraphs[0]
        key_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        key_run = key_paragraph.add_run(key)
        base.set_run_font(key_run, name=base.HEAD_FONT, size=10, bold=True)
        value_paragraph = value_cell.paragraphs[0]
        value_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        value_run = value_paragraph.add_run(value)
        base.set_run_font(value_run, size=10)

    doc.add_page_break()


def build_overview(doc):
    base.add_heading(doc, "一、变更概述与影响分析", 1)
    base.add_para(
        doc,
        "初始版本 baseline-v1 验收通过后，教师按实验安排发布两项变更：CR-01 新增仅面向大二、大三的"
        "年级限定报名；CR-02 在站内消息之外增加模拟邮件通知。按课程要求，先提交变更影响分析，"
        "再从 baseline-v1 创建分支实现，最后执行全量回归并比较可维护性。",
    )
    base.add_table(
        doc,
        ["变更", "核心要求", "验收重点"],
        [
            ("CR-01", "Student 增加 grade（1—4）；年级限定活动仅 grade 2/3 可报名；其他年级明确拒绝", "CR1-01—04；名额、重复、开始时间等公共约束不变；C1—C10 回归"),
            ("CR-02", "报名通过、审核通过/拒绝时新增模拟邮件；失败留痕、不重复、不回滚报名", "CR2-01—05；站内与邮件两渠道；失败与幂等"),
        ],
        widths=[1.8, 8.6, 5.0],
        font_size=8.2,
    )
    base.add_caption(doc, "表 1-1  CR-01 / CR-02 变更范围")

    base.add_para(
        doc,
        "影响分析结论：CR-01 需要新增 Student 字段与一个策略实现，但报名服务主流程可以不改；"
        "CR-02 需要新增邮件记录表、发送器与一个事件订阅者，站内通知与报名服务可以不改。"
        "两项变更都需要数据库迁移：新增 student.grade 列与 email_log 表。",
    )
    base.add_table(
        doc,
        ["模块", "CR-01", "CR-02"],
        [
            ("领域模型", "Student.grade", "EmailLog（新表）"),
            ("策略/事件", "GradeLimitedDirectPolicy（新）", "EmailNotificationObserver（新）"),
            ("服务", "RegistrationService 不修改", "RegistrationService 不修改；MockEmailSender（新）"),
            ("数据库", "student.grade 列", "email_log 表"),
            ("界面", "年级限定提示", "管理员“邮件记录”页"),
        ],
        widths=[3.2, 6.2, 6.2],
        font_size=8.2,
    )
    base.add_caption(doc, "表 1-2  受影响模块")
    base.add_para(
        doc,
        "设计取舍：CR-01 采用“继承直接策略”的方案，而不是在 RegistrationService 中增加年级 if，"
        "以复用名额与“直接通过”逻辑；CR-02 采用观察者而不是在报名服务中直接发邮件，"
        "保持报名事务与通知渠道解耦。两项选择都以“核心服务零修改”为目标，但不把模式本身当作评分理由，"
        "具体收益与成本在第五、六节用差异和测试数据说明。",
    )


def build_cr01(doc):
    base.add_heading(doc, "二、CR-01：年级限定报名", 1)
    base.add_para(
        doc,
        "Student 增加 grade 字段（1—4）。GradeLimitedDirectPolicy 继承 DirectRegistrationPolicy："
        "先判断年级是否属于 {2,3}，不满足返回“仅限大二、大三学生报名”的明确提示；满足时调用父类，"
        "复用名额检查与“已通过”状态。活动开放、重复有效报名仍由 RegistrationService 统一校验。",
    )
    base.add_para(
        doc,
        "既有数据库通过 scripts/migrate_v2.py 添加 student.grade 列，并按学号补齐演示年级；"
        "新库由 create_all 直接建列。迁移只增加列，不删除既有报名与消息。"
        "若未来年级规则需要与审核型组合，再引入可组合规则链更合适；本次选择继承以最小化改动。",
    )
    base.add_para(
        doc,
        "风险控制：迁移脚本先检查列是否存在，可重复执行；年级只影响年级限定策略，直接报名与审核报名的"
        "原有测试全部保留；若迁移失败，报名数据仍在原表中，不会因重建数据库而丢失。",
    )
    base.add_figure(doc, "report_class_delta_v2.png", 14.2, "图 2-1  CR-01 / CR-02 增量类图")
    base.add_table(
        doc,
        ["用例", "场景", "结果", "证据"],
        [
            ("CR1-01", "大二学生报名年级限定活动", "通过", "test_CR1_01_*"),
            ("CR1-02", "大三学生报名年级限定活动", "通过", "test_CR1_02_*"),
            ("CR1-03", "大一学生报名，显示原因", "拒绝", "test_CR1_03_*"),
            ("CR1-04", "大四学生报名，显示原因", "拒绝", "test_CR1_04_*"),
            ("CR1-05", "直接/审核行为不变 + C1—C10 全量回归", "通过", "test_CR1_05_*；42 passed"),
        ],
        widths=[1.8, 9.2, 1.6, 3.2],
        font_size=8.0,
    )
    base.add_caption(doc, "表 2-1  CR-01 验收结果")
    base.add_figure(doc, "08_grade_reject.png", 10.6, "图 2-2  大一学生报名年级限定活动被拒绝并显示原因")


def build_cr02(doc):
    base.add_heading(doc, "三、CR-02：模拟邮件通知", 1)
    base.add_para(
        doc,
        "EmailNotificationObserver 订阅 RegistrationSubmitted（仅 approved）、RegistrationApproved 与 "
        "RegistrationRejected；站内通知观察者保持不变。MockEmailSender 把收件人、主题、内容、状态、错误与时间"
        "写入 EmailLog，通过 EMAIL_SIMULATE_FAILURE 可模拟发送失败。管理员可在“邮件记录”页查看结果。",
    )
    base.add_figure(doc, "report_seq_email.png", 14.0, "图 3-1  站内消息与模拟邮件双渠道时序图")
    base.add_para(
        doc,
        "失败隔离：邮件观察者在事件发布后执行，报名事务已提交；发送失败时观察者内部捕获异常并写入 "
        "EmailLog(status=failed)，不向上抛出，因此不会回滚报名，也不影响站内消息。"
        "幂等：邮箱记录使用 dedup_key = “email:事件名:报名 ID” 唯一约束，写入前查重，同一事件重复发布只保留一条。",
    )
    base.add_table(
        doc,
        ["用例", "场景", "结果", "证据"],
        [
            ("CR2-01", "直接报名通过：站内 + 邮件", "通过", "test_CR2_01_*"),
            ("CR2-02", "审核批准/拒绝：两渠道", "通过", "test_CR2_02_*"),
            ("CR2-03", "模拟邮件失败：报名正确 + failed 日志", "通过", "test_CR2_03_*"),
            ("CR2-04", "重复事件只发一封邮件", "通过", "test_CR2_04_*"),
            ("CR2-05", "C1—C10 全量回归", "通过", "42 passed（全量测试）"),
        ],
        widths=[1.8, 9.2, 1.6, 3.2],
        font_size=8.0,
    )
    base.add_caption(doc, "表 3-1  CR-02 验收结果")


def build_tests(doc):
    base.add_heading(doc, "四、测试与回归", 1)
    base.add_para(
        doc,
        "变更版共 42 条自动化测试：初始版 28 条、CR-01 新增 9 条、CR-02 新增 5 条。"
        "测试使用独立临时 SQLite 数据库，覆盖年级边界、名额、重复报名、活动开始时间、邮件失败、"
        "邮件幂等与页面权限。原始输出保存在 docs/evidence/pytest-change-v2.txt。",
    )
    base.add_table(
        doc,
        ["测试集", "数量", "覆盖内容"],
        [
            ("初始版 C1—C10 与单元测试", "28", "报名、审批、取消、通知、校验、权限、持久化"),
            ("CR-01 年级限定", "9", "大二/大三通过、大一/大四拒绝、公共约束、后台创建"),
            ("CR-02 模拟邮件", "5", "两渠道、失败留痕、幂等、管理员邮件页"),
            ("合计", "42", "0 failed"),
        ],
        widths=[6.4, 1.8, 7.2],
        font_size=8.2,
    )
    base.add_caption(doc, "表 4-1  变更版测试构成")
    base.add_para(
        doc,
        "回归结论：初始版 28 条在 change-v2 上全部通过，C1—C10 无回归；新增 14 条全部通过，"
        "尤其 CR2-03 验证了“邮件失败但报名状态正确”，CR2-04 验证了重复事件只生成一条邮件。"
        "逐条结果见 docs/回归测试表_change-v2.md。",
    )


def build_metrics(doc):
    base.add_heading(doc, "五、可维护性对比", 1)
    base.add_table(
        doc,
        ["指标", "baseline-v1", "change-v2", "变化"],
        [
            ("新增类", "—", "GradeLimitedDirectPolicy、MockEmailSender、EmailNotificationObserver、EmailLog", "+4"),
            ("修改的核心业务类", "—", "RegistrationService 未修改", "0"),
            ("修改文件（app + scripts）", "—", "16 个", "16"),
            ("业务代码新增/删除行", "—", "+361 / −9", "约 352 行净增"),
            ("数据库结构", "—", "student.grade 列、email_log 表", "1 列 + 1 表"),
            ("自动化测试", "28", "42", "+14"),
            ("回归失败", "—", "0", "0"),
            ("代码修改用时", "—", "6 分 33 秒（提交间隔）", "—"),
        ],
        widths=[4.4, 2.8, 6.4, 2.6],
        font_size=8.0,
    )
    base.add_caption(doc, "表 5-1  两版可维护性指标（数据来自 Git 差异与 pytest 证据）")
    base.add_para(
        doc,
        "差异表明两项变更都没有修改 RegistrationService，站内通知观察者也未改动；变化集中在策略层、"
        "观察者层与数据库迁移。代价是新增 1 列、1 表，并需要一次性迁移脚本；邮件事件载荷与去重键是新增的"
        "工程约束。与“把年级 if 写进服务、把发邮件写进报名流程”的做法相比，本方案把改动限制在扩展点内，"
        "但模式本身不是目的，收益以差异和回归结果为准。",
    )


def build_reflection(doc):
    base.add_heading(doc, "六、问题、反思与部署", 1)
    base.add_para(
        doc,
        "问题一：既有数据库没有 student.grade 列，直接启动新模型会报错。处理：先执行 migrate_v2.py 迁移，"
        "再重启服务；迁移按学号补齐年级，保留既有报名与消息。该顺序已写入 README 的升级步骤。",
    )
    base.add_para(
        doc,
        "问题二：邮件发送失败如果直接抛出，会中断事件总线后续处理。处理：观察者内部捕获异常并写 "
        "EmailLog(status=failed)，不向上抛出；报名事务已提交，因此状态不回滚，站内消息也不受影响。",
    )
    base.add_para(
        doc,
        "问题三：同一事件可能因重试或重复发布产生多封邮件。处理：写入前按 dedup_key 查重，并用唯一约束兜底；"
        "测试 test_CR2_04 重复发布同一批准事件，只保留一条邮件记录。",
    )
    base.add_para(
        doc,
        "部署：change-v2 已更新到原云服务器与原公网地址，升级步骤为 git pull → migrate_v2.py → "
        "seed_change_demo.py → 重启 campus-event，访问地址不变。实验报告与测试证据均已提交到代码仓库。",
    )
    base.add_para(
        doc,
        "反思：两项变更验证了策略与观察者扩展点的作用，但也暴露了事件契约、数据库迁移和通知去重等"
        "工程成本。若系统继续演进，下一步应引入正式迁移工具、邮件重试队列，并为观察者顺序与失败策略"
        "补充可观测指标。",
    )


def main():
    document = base.setup_document()
    document.core_properties.title = "实验二 CR-01 / CR-02 需求变更实施与分析报告"
    build_cover(document)
    build_overview(document)
    build_cr01(document)
    build_cr02(document)
    build_tests(document)
    build_metrics(document)
    build_reflection(document)
    document.save(str(OUT))
    print("saved", OUT)


if __name__ == "__main__":
    main()
