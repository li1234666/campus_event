"""生成实验报告专用的简化设计图（大字号，适合 15cm 宽插入）。

详细的类图与时序图仍保留在 make_diagrams.py 生成的版本中，供 docs/设计说明.md 使用。
运行：python docs/diagrams/make_report_diagrams.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False

OUT = Path(__file__).resolve().parent
INK = "#0f172a"
MUTED = "#475569"
BLUE = "#1d4ed8"
TEAL = "#0f766e"
PURPLE = "#7c3aed"
AMBER = "#b45309"
RED = "#be123c"
GREY = "#64748b"


def canvas(width_in, height_in):
    fig = plt.figure(figsize=(width_in, height_in), dpi=220)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width_in * 10)
    ax.set_ylim(0, height_in * 10)
    ax.axis("off")
    return fig, ax


def box(ax, cx, cy, width, name, stereotype=None, color=BLUE, height=None):
    header = ([stereotype] if stereotype else []) + [name]
    height = height or (4.6 * len(header) + 2.2)
    name_size = 11 if len(name) <= 15 else 8.8
    ax.add_patch(
        FancyBboxPatch(
            (cx - width / 2, cy - height / 2),
            width,
            height,
            boxstyle="round,pad=0,rounding_size=0.8",
            facecolor="white",
            edgecolor=color,
            linewidth=1.4,
            zorder=3,
        )
    )
    total = len(header)
    for index, line in enumerate(header):
        y = cy + height / 2 - 2.3 - index * 4.6
        ax.text(
            cx, y, line,
            ha="center", va="center",
            fontsize=name_size if index == total - 1 else 8.5,
            fontweight="bold" if index == total - 1 else "normal",
            color=INK if index == total - 1 else MUTED,
            zorder=4,
        )
    return {"cx": cx, "cy": cy, "w": width, "h": height,
            "top": cy + height / 2, "bottom": cy - height / 2,
            "left": cx - width / 2, "right": cx + width / 2}


def arrow(ax, start, end, label="", dashed=False, color=MUTED, head="-|>",
          rad=0.0, fs=8, lx=None, ly=None, hollow=False):
    ax.add_patch(
        FancyArrowPatch(
            start, end,
            arrowstyle=head,
            mutation_scale=11,
            linewidth=1.2,
            color=color,
            linestyle=(0, (4, 2.5)) if dashed else "solid",
            connectionstyle=f"arc3,rad={rad}",
            shrinkA=2, shrinkB=2,
            zorder=2,
            facecolor="white" if hollow else color,
        )
    )
    if label:
        ax.text(
            lx if lx is not None else (start[0] + end[0]) / 2,
            ly if ly is not None else (start[1] + end[1]) / 2,
            label, fontsize=fs, color=color, ha="center", va="center",
            backgroundcolor="white", zorder=5,
        )


def actor(ax, x, y, label):
    ax.add_patch(plt.Circle((x, y + 4), 1.1, facecolor="white", edgecolor=INK, lw=1.3, zorder=4))
    ax.plot([x, x], [y + 2.9, y + 0.5], color=INK, lw=1.3, zorder=4)
    ax.plot([x - 2, x + 2], [y + 2.2, y + 2.2], color=INK, lw=1.3, zorder=4)
    ax.plot([x, x - 1.6], [y + 0.5, y - 1.5], color=INK, lw=1.3, zorder=4)
    ax.plot([x, x + 1.6], [y + 0.5, y - 1.5], color=INK, lw=1.3, zorder=4)
    ax.text(x, y - 3.2, label, fontsize=10, ha="center", fontweight="bold", color=INK, zorder=4)


def usecase(ax, x, y, text):
    ax.add_patch(Ellipse((x, y), 21, 6.6, facecolor="#f8fafc", edgecolor=TEAL, lw=1.2, zorder=3))
    ax.text(x, y, text, fontsize=10, ha="center", va="center", color=INK, zorder=4)


def build_domain():
    fig, ax = canvas(8.0, 4.8)
    account = box(ax, 13, 37, 20, "Account", color=BLUE)
    student = box(ax, 13, 20, 20, "Student", color=BLUE)
    activity = box(ax, 42, 37, 24, "Activity", color=BLUE)
    registration = box(ax, 42, 16, 24, "Registration", color=BLUE)
    message = box(ax, 67, 27, 20, "Message", color=BLUE)

    arrow(ax, (13, account["bottom"]), (13, student["top"]), label="1      0..1", fs=7.8)
    arrow(ax, (23, 20), (30, 16), label="1 报名 *", fs=7.8, lx=26.5, ly=18.8)
    arrow(ax, (42, activity["bottom"]), (42, registration["top"]), label="1      0..*", fs=7.8, lx=45.5)
    arrow(ax, (registration["right"], 16), (message["left"], 24), label="通知 0..*", fs=7.8, rad=0.2, lx=60, ly=21)

    ax.text(40, 3.2, "Account 只负责认证，Student 保存学生身份；Registration 关联学生与活动。",
            fontsize=7.6, color=MUTED, ha="center")
    fig.savefig(OUT / "report_class_domain.png", dpi=220)
    plt.close(fig)


def build_patterns():
    fig, ax = canvas(8.6, 5.4)
    box(ax, 13, 46, 20, "ActivityService", color=TEAL)
    registration = box(ax, 42, 46, 24, "RegistrationService", color=TEAL)
    box(ax, 71, 46, 18, "StatisticsService", color=TEAL)

    policy = box(ax, 16, 32, 26, "RegistrationPolicy", stereotype="«abstract»", color=PURPLE)
    bus = box(ax, 47, 32, 16, "EventBus", color=TEAL)
    observer = box(ax, 71, 32, 21, "NotificationObserver", color=PURPLE)
    direct = box(ax, 11, 13, 21, "DirectRegistrationPolicy", color=PURPLE)
    review = box(ax, 34, 13, 21, "ReviewRegistrationPolicy", color=PURPLE)
    event = box(ax, 60, 13, 22, "RegistrationEvent", stereotype="«abstract»", color=AMBER)

    arrow(ax, (registration["left"], 46), (policy["right"], 34), label="«use»", fs=7.6, lx=29, ly=40, dashed=True)
    arrow(ax, (42, registration["bottom"]), (47, bus["top"]), label="publish()", fs=7.4, lx=46, ly=39, dashed=True)
    arrow(ax, (bus["right"], 32), (observer["left"], 32), label="«notify»", fs=7.4, lx=60, ly=34, dashed=True)
    arrow(ax, (observer["cx"] - 4, observer["bottom"]), (event["right"], 15), label="handle()", fs=7.4, lx=70, ly=23, dashed=True, rad=-0.05)
    arrow(ax, (bus["right"] - 4, bus["bottom"]), (event["left"] + 3, event["top"]), label="publish", fs=7.4, lx=55, ly=23, dashed=True)
    arrow(ax, (direct["cx"], direct["top"]), (policy["left"] + 7, policy["bottom"]), label="继承", fs=7.4, lx=12, ly=22, hollow=True)
    arrow(ax, (review["cx"], review["top"]), (policy["right"] - 7, policy["bottom"]), label="继承", fs=7.4, lx=35, ly=22, hollow=True)

    ax.text(43, 1.8, "事件子类：RegistrationSubmitted / Approved / Rejected / Cancelled（省略）",
            fontsize=7.2, color=MUTED, ha="center")
    fig.savefig(OUT / "report_class_patterns.png", dpi=220)
    plt.close(fig)


def build_use_case():
    fig, ax = canvas(9.2, 5.6)
    ax.add_patch(FancyBboxPatch((25, 3), 52, 47, boxstyle="round,pad=0,rounding_size=1.2",
                                facecolor="#fbfdff", edgecolor=MUTED, lw=1.2, linestyle="--", zorder=1))
    ax.text(51, 47.5, "校园活动报名与管理系统", fontsize=8.5, color=MUTED, ha="center")
    actor(ax, 9, 33, "学生")
    actor(ax, 85, 16, "管理员")

    student_cases = [(42, 42, "浏览活动"), (42, 33, "活动详情"), (42, 24, "报名活动"),
                     (42, 15, "取消报名"), (42, 7.5, "我的报名 / 消息")]
    admin_cases = [(66, 39, "发布 / 编辑活动"), (66, 27, "审批报名"), (66, 15, "下架 / 统计")]

    for x, y, text in student_cases:
        usecase(ax, x, y, text)
    for x, y, text in admin_cases:
        usecase(ax, x, y, text)

    for x, y, _ in student_cases:
        ax.plot([11.2, x - 10.5], [35, y], color="#94a3b8", lw=1.0, zorder=2)
    for x, y, _ in admin_cases:
        ax.plot([83, x + 10.5], [18, y], color="#94a3b8", lw=1.0, zorder=2)

    fig.savefig(OUT / "report_use_case.png", dpi=220)
    plt.close(fig)


def build_sequence():
    width, height = 8.6, 5.8
    fig, ax = canvas(width, height)
    participants = ["学生", "活动详情视图", "RegistrationService", "RegistrationPolicy",
                    "数据库", "EventBus", "通知观察者"]
    n = len(participants)
    left, right = 8, width * 10 - 8
    xs = [left + (right - left) * i / (n - 1) for i in range(n)]
    spacing = (right - left) / (n - 1)
    box_w = spacing - 1.0
    top = height * 10 - 4
    for label, x in zip(participants, xs):
        ax.add_patch(FancyBboxPatch((x - box_w / 2, top - 6), box_w, 6,
                                    boxstyle="round,pad=0,rounding_size=0.6",
                                    facecolor="#f8fafc", edgecolor=MUTED, lw=1.1, zorder=2))
        ax.text(x, top - 3, label, fontsize=7.8, ha="center", va="center", color=INK, zorder=3)
        ax.plot([x, x], [top - 6, 2], color="#94a3b8", lw=0.9, linestyle=(0, (3, 3)), zorder=1)

    steps = [
        ("学生", "活动详情视图", "提交报名"),
        ("活动详情视图", "RegistrationService", "submit(activity_id, student_id)"),
        ("RegistrationService", "数据库", "校验活动与重复报名"),
        ("RegistrationService", "RegistrationPolicy", "decide(context)"),
        ("RegistrationPolicy", "RegistrationService", "Decision(已通过)", "return"),
        ("RegistrationService", "数据库", "保存报名并提交"),
        ("RegistrationService", "EventBus", "publish(Submitted)"),
        ("EventBus", "通知观察者", "handle(event)"),
        ("通知观察者", "数据库", "写入站内消息"),
        ("活动详情视图", "学生", "提示“报名成功”", "return"),
    ]
    x_index = {label: x for label, x in zip(participants, xs)}
    y = top - 6 - 5
    for step in steps:
        source, target, label = step[0], step[1], step[2]
        dashed = len(step) > 3
        x1, x2 = x_index[source], x_index[target]
        arrow(ax, (x1, y), (x2, y), color="#334155" if not dashed else "#64748b",
              dashed=dashed, head="->")
        ax.text((x1 + x2) / 2, y + 1.0, label, fontsize=7.8, ha="center", va="bottom",
                color=INK, backgroundcolor="white", zorder=6)
        y -= 4.5
    fig.savefig(OUT / "report_seq_direct.png", dpi=220)
    plt.close(fig)


def build_delta_v2():
    fig, ax = canvas(9.2, 5.4)
    ax.text(20, 51, "CR-01：年级限定报名", fontsize=9.5, fontweight="bold", color=INK, ha="center")
    ax.text(70, 51, "CR-02：模拟邮件通知", fontsize=9.5, fontweight="bold", color=INK, ha="center")

    student = box(ax, 16, 44, 22, "Student", color=BLUE)
    grade = box(ax, 16, 30, 30, "GradeLimitedDirectPolicy", stereotype="«新增»", color=RED)
    direct = box(ax, 16, 12, 28, "DirectRegistrationPolicy", color=GREY)
    arrow(ax, (16, student["bottom"]), (16, grade["top"]), label="grade", fs=7.6, dashed=True)
    arrow(ax, (16, grade["bottom"]), (16, direct["top"]), label="继承并复用名额", fs=7.2, lx=24, ly=21, hollow=True)

    bus = box(ax, 67, 44, 18, "EventBus", color=TEAL)
    observer = box(ax, 67, 30, 28, "EmailNotificationObserver", stereotype="«新增»", color=RED)
    sender = box(ax, 45, 12, 22, "MockEmailSender", stereotype="«新增»", color=RED)
    log = box(ax, 77, 12, 18, "EmailLog", stereotype="«新增表»", color=RED)

    arrow(ax, (67, bus["bottom"]), (67, observer["top"]), label="notify", fs=7.6, dashed=True)
    arrow(ax, (observer["left"] + 6, observer["bottom"]), (sender["right"], sender["top"]), label="send()", fs=7.2, lx=55, ly=20)
    arrow(ax, (sender["right"], 12), (log["left"], 12), label="write", fs=7.2, lx=63, ly=14)
    ax.text(70, 3.2, "dedup_key 去重；失败写 failed 日志，不回滚报名", fontsize=7.4, color=MUTED, ha="center")
    fig.savefig(OUT / "report_class_delta_v2.png", dpi=220)
    plt.close(fig)


def build_seq_email():
    width, height = 9.2, 5.8
    fig, ax = canvas(width, height)
    participants = ["业务服务", "EventBus", "站内通知", "邮件通知", "MockEmailSender", "EmailLog"]
    n = len(participants)
    left, right = 8, width * 10 - 8
    xs = [left + (right - left) * i / (n - 1) for i in range(n)]
    spacing = (right - left) / (n - 1)
    box_w = spacing - 1.2
    top = height * 10 - 4
    for label, x in zip(participants, xs):
        ax.add_patch(FancyBboxPatch((x - box_w / 2, top - 6), box_w, 6,
                                    boxstyle="round,pad=0,rounding_size=0.6",
                                    facecolor="#f8fafc", edgecolor=MUTED, lw=1.1, zorder=2))
        ax.text(x, top - 3, label, fontsize=7.6, ha="center", va="center", color=INK, zorder=3)
        ax.plot([x, x], [top - 6, 2], color="#94a3b8", lw=0.9, linestyle=(0, (3, 3)), zorder=1)

    steps = [
        ("业务服务", "EventBus", "publish(Approved)"),
        ("EventBus", "站内通知", "handle() → 写 Message"),
        ("EventBus", "邮件通知", "handle()"),
        ("邮件通知", "EmailLog", "按 dedup_key 查重"),
        ("邮件通知", "MockEmailSender", "send(recipient, subject, content)"),
        ("MockEmailSender", "EmailLog", "写入 sent / failed"),
        ("EventBus", "邮件通知", "失败时仅记录，不回滚报名", "return"),
    ]
    x_index = {label: x for label, x in zip(participants, xs)}
    y = top - 6 - 5
    for step in steps:
        source, target, label = step[0], step[1], step[2]
        dashed = len(step) > 3
        x1, x2 = x_index[source], x_index[target]
        arrow(ax, (x1, y), (x2, y), color="#334155" if not dashed else "#64748b",
              dashed=dashed, head="->")
        ax.text((x1 + x2) / 2, y + 1.0, label, fontsize=7.2, ha="center", va="bottom",
                color=INK, backgroundcolor="white", zorder=6)
        y -= 4.8
    fig.savefig(OUT / "report_seq_email.png", dpi=220)
    plt.close(fig)


def main():
    build_domain()
    build_patterns()
    build_use_case()
    build_sequence()
    build_delta_v2()
    build_seq_email()
    print("report diagrams written to", OUT)


if __name__ == "__main__":
    main()
