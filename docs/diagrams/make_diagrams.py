"""生成实验二设计图（用例图、类图、时序图）。

运行：python docs/diagrams/make_diagrams.py --version v1
输出：docs/diagrams/*.png
"""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DengXian"]
plt.rcParams["axes.unicode_minus"] = False

OUT_DIR = Path(__file__).resolve().parent
ACCENT = {
    "entity": "#1d4ed8",
    "service": "#0f766e",
    "pattern": "#7c3aed",
    "event": "#b45309",
    "ui": "#475569",
}
INK = "#0f172a"
MUTED = "#475569"


def _canvas(width_in: float, height_in: float):
    fig = plt.figure(figsize=(width_in, height_in), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, width_in * 10)
    ax.set_ylim(0, height_in * 10)
    ax.axis("off")
    return fig, ax


def _class_box(ax, cx, cy, width, name, attrs=(), methods=(), stereotype=None, accent=None):
    accent = accent or ACCENT["entity"]
    line_h = 1.75
    pad = 1.0
    header = ([f"«{stereotype}»"] if stereotype else []) + [name]
    h_header = len(header) * line_h + pad * 1.2
    h_attrs = (len(attrs) * line_h + pad) if attrs else 0
    h_methods = (len(methods) * line_h + pad) if methods else 0
    total = h_header + h_attrs + h_methods
    y0 = cy - total / 2
    ax.add_patch(
        FancyBboxPatch(
            (cx - width / 2, y0),
            width,
            total,
            boxstyle="round,pad=0,rounding_size=1.0",
            facecolor="white",
            edgecolor=accent,
            linewidth=1.2,
            zorder=2,
        )
    )
    cursor = y0 + total - pad * 0.6
    for index, line in enumerate(header):
        is_name = index == len(header) - 1
        ax.text(
            cx,
            cursor - line_h / 2,
            line,
            ha="center",
            va="center",
            fontsize=8.8 if is_name else 7.2,
            fontweight="bold",
            color=INK,
            zorder=3,
        )
        cursor -= line_h
    ax.plot([cx - width / 2, cx + width / 2], [cursor + 0.15, cursor + 0.15], color=accent, lw=0.7, zorder=3)
    cursor -= pad * 0.55
    for line in attrs:
        ax.text(cx - width / 2 + 1.2, cursor - line_h / 2, line, fontsize=7.1, color=MUTED, ha="left", va="center", zorder=3)
        cursor -= line_h
    if attrs and methods:
        ax.plot([cx - width / 2, cx + width / 2], [cursor + 0.15, cursor + 0.15], color=accent, lw=0.6, zorder=3)
        cursor -= pad * 0.4
    for line in methods:
        ax.text(cx - width / 2 + 1.2, cursor - line_h / 2, line, fontsize=7.1, color="#1e293b", ha="left", va="center", zorder=3)
        cursor -= line_h
    return {"cx": cx, "cy": cy, "w": width, "h": total, "top": y0 + total, "bottom": y0,
            "left": cx - width / 2, "right": cx + width / 2}


def _edge(ax, start, end, *, dashed=False, head="->", label="", color="#334155",
          rad=0.0, lw=1.0, fs=6.8, label_xy=None, hollow=False):
    arrow = FancyArrowPatch(
        start,
        end,
        arrowstyle=head,
        mutation_scale=10,
        linewidth=lw,
        color=color,
        linestyle=(0, (4, 2.5)) if dashed else "solid",
        connectionstyle=f"arc3,rad={rad}",
        shrinkA=2,
        shrinkB=2,
        zorder=1,
        facecolor="white" if hollow else color,
    )
    ax.add_patch(arrow)
    if label:
        mx, my = label_xy if label_xy else ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)
        ax.text(mx, my, label, fontsize=fs, color=color, ha="center", va="center",
                backgroundcolor="white", zorder=4)


def _actor(ax, x, y, label):
    ax.add_patch(plt.Circle((x, y + 4.2), 1.1, facecolor="white", edgecolor=INK, lw=1.1, zorder=3))
    ax.plot([x, x], [y + 3.1, y + 0.6], color=INK, lw=1.1, zorder=3)
    ax.plot([x - 2.0, x + 2.0], [y + 2.4, y + 2.4], color=INK, lw=1.1, zorder=3)
    ax.plot([x, x - 1.6], [y + 0.6, y - 1.4], color=INK, lw=1.1, zorder=3)
    ax.plot([x, x + 1.6], [y + 0.6, y - 1.4], color=INK, lw=1.1, zorder=3)
    ax.text(x, y - 3.0, label, fontsize=9, ha="center", va="center", fontweight="bold", color=INK, zorder=3)


def _usecase(ax, x, y, text, width=26, height=9):
    ax.add_patch(Ellipse((x, y), width, height, facecolor="#f8fafc", edgecolor=ACCENT["service"], lw=1.1, zorder=2))
    ax.text(x, y, text, fontsize=8.2, ha="center", va="center", color=INK, zorder=3)


def build_use_case():
    fig, ax = _canvas(14, 9.6)
    ax.text(70, 92, "CampusEvent 系统用例图", fontsize=14, ha="center", fontweight="bold", color=INK)
    ax.add_patch(FancyBboxPatch((24, 8), 92, 76, boxstyle="round,pad=0,rounding_size=1.5",
                                facecolor="#fbfdff", edgecolor=MUTED, lw=1.1, linestyle="--", zorder=0))
    ax.text(70, 80.5, "校园活动报名与管理系统", fontsize=9, color=MUTED, ha="center")

    _actor(ax, 13, 55, "学生")
    _actor(ax, 130, 55, "管理员")

    student_cases = [
        (50, 76, "浏览 / 搜索活动"),
        (50, 66, "查看活动详情"),
        (50, 56, "报名活动"),
        (50, 46, "取消报名"),
        (50, 36, "查看我的报名"),
        (50, 26, "查看站内消息"),
    ]
    admin_cases = [
        (90, 70, "发布 / 编辑活动"),
        (90, 58, "审批报名"),
        (90, 46, "下架活动"),
        (90, 34, "查看报名统计"),
    ]
    for x, y, text in student_cases:
        _usecase(ax, x, y, text, width=26, height=8.2)
    for x, y, text in admin_cases:
        _usecase(ax, x, y, text, width=26, height=8.2)

    for x, y, _ in student_cases:
        ax.plot([15.2, x - 13.2], [56.5, y], color="#94a3b8", lw=0.9, zorder=1)
    for x, y, _ in admin_cases:
        ax.plot([128.2, x + 13.2], [56.5, y], color="#94a3b8", lw=0.9, zorder=1)

    ax.text(70, 11.5, "报名活动包含名额校验、重复报名校验与策略选择；审批包含批准与拒绝。",
            fontsize=7.2, color=MUTED, ha="center")
    fig.savefig(OUT_DIR / "use_case.png", dpi=200)
    plt.close(fig)


def build_class_domain():
    fig, ax = _canvas(14, 7.4)
    ax.text(70, 69, "CampusEvent 领域模型类图", fontsize=14, ha="center", fontweight="bold", color=INK)
    account = _class_box(ax, 26, 54, 36, "Account", ["- username", "- password_hash", "- role"], ["+ is_admin()"], accent=ACCENT["entity"])
    student = _class_box(ax, 26, 30, 36, "Student", ["- student_no", "- name"], accent=ACCENT["entity"])
    activity = _class_box(ax, 76, 53, 40, "Activity", ["- title, category", "- start_at, location", "- capacity, policy_type", "- is_deleted"], ["+ is_open()"], accent=ACCENT["entity"])
    registration = _class_box(ax, 76, 25, 40, "Registration", ["- status", "- created_at, updated_at"], accent=ACCENT["entity"])
    _class_box(ax, 119, 53, 32, "Message", ["- content, is_read", "- dedup_key", "- student_id, activity_id"], accent=ACCENT["entity"])

    _edge(ax, (26, account["bottom"]), (26, student["top"]), label="1        0..1", fs=7, color=ACCENT["entity"])
    _edge(ax, (44, student["cy"] + 3), (56, registration["cy"] + 3), label="1 报名 *", fs=7, color=ACCENT["entity"], rad=-0.15)
    _edge(ax, (76, activity["bottom"]), (76, registration["top"]), label="1        0..*", fs=7, color=ACCENT["entity"])
    _edge(ax, (96, registration["cy"]), (103, registration["cy"] + 20), label="通知 0..*", fs=7, color=ACCENT["entity"], rad=0.2)
    ax.text(70, 2.5, "职责：Activity 承载活动信息与报名策略类型；Registration 保存报名状态；Message 由报名事件驱动写入。",
            fontsize=7.2, color=MUTED, ha="center")
    fig.savefig(OUT_DIR / "class_domain.png", dpi=200)
    plt.close(fig)


def build_class_patterns(version="v1"):
    fig, ax = _canvas(14, 10.4)
    suffix = "（初始版 baseline-v1）" if version == "v1" else "（变更版 change-v2）"
    ax.text(70, 100, "服务与设计模式类图" + suffix, fontsize=14, ha="center", fontweight="bold", color=INK)

    _class_box(ax, 22, 88, 34, "ActivityService", methods=["+ create/update/delete", "+ list/categories"], accent=ACCENT["service"])
    registration_service = _class_box(ax, 68, 88, 46, "RegistrationService", methods=["+ submit()", "+ cancel()", "+ approve() / reject()"], accent=ACCENT["service"])
    _class_box(ax, 119, 88, 30, "StatisticsService", methods=["+ activity_stats()"], accent=ACCENT["service"])

    policy = _class_box(ax, 24, 62, 42, "RegistrationPolicy", stereotype="abstract",
                        methods=["+ decide(context)", "+ can_cancel(status)", "+ can_approve(status)"], accent=ACCENT["pattern"])
    direct = _class_box(ax, 16, 40, 26, "DirectRegistrationPolicy", methods=["+ decide()"], accent=ACCENT["pattern"])
    review = _class_box(ax, 46, 40, 26, "ReviewRegistrationPolicy", methods=["+ decide()"], accent=ACCENT["pattern"])

    bus = _class_box(ax, 70, 62, 34, "EventBus", methods=["+ subscribe(event, handler)", "+ publish(event)"], accent=ACCENT["service"])
    observer = _class_box(ax, 112, 62, 40, "NotificationObserver", methods=["+ handle(event)"], accent=ACCENT["pattern"])

    event = _class_box(ax, 72, 20, 40, "RegistrationEvent", stereotype="abstract",
                       attrs=["- registration_id", "- activity_id, status"], accent=ACCENT["event"])
    event_classes = [("RegistrationSubmitted", 24), ("RegistrationApproved", 55),
                     ("RegistrationRejected", 86), ("RegistrationCancelled", 117)]
    for name, x in event_classes:
        _class_box(ax, x, 7, 27, name, accent=ACCENT["event"])

    _edge(ax, (45, 83.4), (45, 67.5), dashed=True, label="«use» decide()", color=ACCENT["pattern"], fs=6.5)
    _edge(ax, (direct["cx"], direct["top"]), (policy["left"] + 10, policy["bottom"]), head="-|>", hollow=True, color=ACCENT["pattern"], label="继承", fs=6.5)
    _edge(ax, (review["cx"], review["top"]), (policy["right"] - 7, policy["bottom"]), head="-|>", hollow=True, color=ACCENT["pattern"])
    _edge(ax, (registration_service["cx"], registration_service["bottom"]), (bus["cx"], bus["top"]), dashed=True, label="publish()", color=ACCENT["service"], fs=6.5)
    _edge(ax, (bus["right"], bus["cy"] + 2.5), (observer["left"], observer["cy"] + 2.5), dashed=True, label="«notify»", color=ACCENT["pattern"], fs=6.4)
    _edge(ax, (observer["cx"] - 8, observer["bottom"]), (event["right"], event["cy"] + 6), dashed=True, label="handle()", color=ACCENT["event"], fs=6.4, rad=-0.08)
    _edge(ax, (bus["cx"] + 8, bus["bottom"]), (event["cx"] + 8, event["top"]), dashed=True, label="publish", color=ACCENT["event"], fs=6.4)
    for _name, x in event_classes:
        _edge(ax, (x, 9.5), (72, event["bottom"]), head="-|>", hollow=True, color=ACCENT["event"], lw=0.8)

    if version == "v2":
        waitlist = _class_box(ax, 78, 40, 30, "WaitlistRegistrationPolicy", stereotype="新增",
                              methods=["+ decide()"], accent="#be123c")
        promotion = _class_box(ax, 112, 40, 40, "WaitlistPromotionObserver", stereotype="新增",
                               methods=["+ handle(event)"], accent="#be123c")
        _edge(ax, (waitlist["cx"], waitlist["top"]), (policy["right"] - 1, policy["bottom"] + 1),
              head="-|>", hollow=True, color="#be123c", label="继承 Review", fs=6.2)
        _edge(ax, (promotion["cx"], promotion["top"]), (event["right"], event["cy"] + 8),
              dashed=True, color="#be123c", label="handle(Cancelled)", fs=6.2)
        _edge(ax, (promotion["cx"], promotion["bottom"]), (event["right"] + 4, event["cy"] + 8),
              dashed=True, color="#be123c", fs=6.2)

    ax.text(70, 1.2, "说明：策略模式使报名规则可替换；观察者模式将「报名事件」与「站内通知写入」解耦。",
            fontsize=7.2, color=MUTED, ha="center")
    fig.savefig(OUT_DIR / f"class_patterns_{version}.png", dpi=200)
    plt.close(fig)


def _sequence(filename, title, participants, steps):
    width = 13.2
    height = max(6.4, 0.52 * len(steps) + 3.0)
    fig, ax = _canvas(width, height)
    ax.text(width * 5, height * 10 - 4, title, fontsize=13.5, ha="center", fontweight="bold", color=INK)

    n = len(participants)
    left, right = 10.0, width * 10 - 10.0
    xs = [left + (right - left) * i / (n - 1) for i in range(n)]
    spacing = (right - left) / (n - 1)
    box_w = min(23.0, spacing - 1.4)
    header_top = height * 10 - 8
    header_h = 6.0
    for (_key, label), x in zip(participants, xs):
        ax.add_patch(FancyBboxPatch((x - box_w / 2, header_top - header_h), box_w, header_h,
                                    boxstyle="round,pad=0,rounding_size=0.8",
                                    facecolor="#f8fafc", edgecolor=MUTED, lw=1.0, zorder=2))
        ax.text(x, header_top - header_h / 2, label, fontsize=7.2, ha="center", va="center", color=INK, zorder=3)
        ax.plot([x, x], [header_top - header_h, 3], color="#94a3b8", lw=0.9, linestyle=(0, (3, 3)), zorder=1)

    index = {key: x for (key, _), x in zip(participants, xs)}
    y = header_top - header_h - 5.0
    for step in steps:
        source, target = step["from"], step["to"]
        x1, x2 = index[source], index[target]
        dashed = step.get("dashed", False)
        _edge(ax, (x1, y), (x2, y), dashed=dashed, head="->", color="#334155" if not dashed else "#64748b", lw=1.0)
        label = step["text"]
        ax.text((x1 + x2) / 2, y + 1.0, label, fontsize=6.8, ha="center", va="bottom", color=INK,
                bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.9), zorder=4)
        y -= 5.2
    fig.savefig(OUT_DIR / filename, dpi=200)
    plt.close(fig)


def build_sequences_v1():
    _sequence(
        "seq_direct.png",
        "时序图：直接报名（直接报名活动）",
        [("user", "学生"), ("view", "活动详情视图"), ("service", "RegistrationService"),
         ("policy", "DirectRegistrationPolicy"), ("db", "数据库"), ("bus", "EventBus"), ("observer", "NotificationObserver")],
        [
            {"from": "user", "to": "view", "text": "POST /activities/{id}/register"},
            {"from": "view", "to": "service", "text": "submit(activity_id, student_id)"},
            {"from": "service", "to": "db", "text": "校验活动状态 / 重复有效报名"},
            {"from": "service", "to": "policy", "text": "decide(context)"},
            {"from": "policy", "to": "service", "text": "Decision(已通过)", "dashed": True},
            {"from": "service", "to": "db", "text": "新增 Registration(status=已通过)；commit"},
            {"from": "service", "to": "bus", "text": "publish(RegistrationSubmitted)"},
            {"from": "bus", "to": "observer", "text": "handle(event)"},
            {"from": "observer", "to": "db", "text": "写入 Message（dedup_key 去重）"},
            {"from": "service", "to": "view", "text": "返回报名结果", "dashed": True},
            {"from": "view", "to": "user", "text": "提示“报名成功”", "dashed": True},
        ],
    )
    _sequence(
        "seq_review_apply.png",
        "时序图：审核型活动报名（进入待审核）",
        [("user", "学生"), ("view", "活动详情视图"), ("service", "RegistrationService"),
         ("policy", "ReviewRegistrationPolicy"), ("db", "数据库"), ("bus", "EventBus"), ("observer", "NotificationObserver")],
        [
            {"from": "user", "to": "view", "text": "POST /activities/{id}/register"},
            {"from": "view", "to": "service", "text": "submit(activity_id, student_id)"},
            {"from": "service", "to": "db", "text": "校验活动状态 / 重复有效报名"},
            {"from": "service", "to": "policy", "text": "decide(context)"},
            {"from": "policy", "to": "service", "text": "Decision(待审核)", "dashed": True},
            {"from": "service", "to": "db", "text": "新增 Registration(status=待审核)；commit"},
            {"from": "service", "to": "bus", "text": "publish(RegistrationSubmitted)"},
            {"from": "bus", "to": "observer", "text": "handle(event)"},
            {"from": "observer", "to": "db", "text": "写入 Message（等待审核通知）"},
            {"from": "view", "to": "user", "text": "展示“待审核”状态", "dashed": True},
        ],
    )
    _sequence(
        "seq_approval.png",
        "时序图：管理员审批报名（批准）",
        [("admin", "管理员"), ("view", "报名审批页面"), ("service", "RegistrationService"),
         ("db", "数据库"), ("bus", "EventBus"), ("observer", "NotificationObserver")],
        [
            {"from": "admin", "to": "view", "text": "POST /registrations/{id}/approve"},
            {"from": "view", "to": "service", "text": "approve(registration_id, admin)"},
            {"from": "service", "to": "db", "text": "读取报名与活动，统计已通过人数"},
            {"from": "service", "to": "db", "text": "校验 capacity > approved_count（满员则失败）"},
            {"from": "service", "to": "db", "text": "更新 Registration.status=已通过；commit"},
            {"from": "service", "to": "bus", "text": "publish(RegistrationApproved)"},
            {"from": "bus", "to": "observer", "text": "handle(event)"},
            {"from": "observer", "to": "db", "text": "写入 Message（审核通过通知）"},
            {"from": "service", "to": "view", "text": "返回审批结果", "dashed": True},
            {"from": "view", "to": "admin", "text": "提示“已批准并通知学生”", "dashed": True},
        ],
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--version", default="v1", choices=["v1", "v2"])
    args = parser.parse_args()

    if args.version == "v1":
        build_use_case()
        build_class_domain()
        build_class_patterns("v1")
        build_sequences_v1()
    else:
        build_use_case()
        build_class_domain()
        build_class_patterns("v2")
        build_sequences_v1()
    print("diagrams written to", OUT_DIR)


if __name__ == "__main__":
    main()

