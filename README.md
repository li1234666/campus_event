# CampusEvent · 校园活动报名与管理系统

> 《软件工程》实验二 · 基于设计模式的校园活动报名与管理系统
>
> Flask 3 + SQLite + SQLAlchemy 2 + pytest

CampusEvent 是一个校园活动报名系统：管理员发布活动、审批报名，学生浏览活动、报名与取消，报名结果通过站内消息（及模拟邮件）通知。系统以**策略模式**表达可变化的报名规则，以**观察者模式（领域事件 + 事件总线）**解耦报名业务与通知机制，并通过 CR-01（年级限定报名）与 CR-02（模拟邮件通知）验证设计的可扩展性。

当前仓库包含两个可追踪版本：`baseline-v1`（初始验收）与 `change-v2`（CR-01 / CR-02 完成版），自动化测试 42 条。

## 功能清单

- **活动管理**：管理员创建、编辑、下架活动，设置名称、类别、时间、地点、人数上限与报名方式。
- **活动浏览**：学生按名称、类别与报名方式筛选活动，查看详情与名额情况。
- **直接报名**：名额充足时提交即通过，并写入站内消息。
- **审核报名**：提交后进入待审核，管理员批准或拒绝；批准时再次检查剩余名额。
- **年级限定报名（CR-01）**：仅大二、大三学生可报名；其他年级收到明确提示，名额/重复/开始时间等公共约束不变。
- **模拟邮件通知（CR-02）**：报名通过、审核通过/拒绝时，在站内消息之外写入模拟邮件记录；失败留痕、不重复发送、不回滚报名。
- **报名约束**：活动开始后不可报名/取消；同一活动禁止重复有效报名；已通过名额满后不可再批准。
- **状态管理**：待审核 / 已通过 / 已拒绝 / 已取消，取消与拒绝记录保留历史。
- **站内通知**：报名与审核结果写入消息列表，支持未读计数与已读标记。
- **统计**：按活动查看已通过数、待审核数与剩余名额。
- **持久化**：SQLite 本地存储，重启服务后数据不变。
- **软删除**：删除活动仅下架，报名与消息历史保留。

## 设计模式与关键决策

| 关注点 | 方案 | 说明 |
| --- | --- | --- |
| 报名规则变化 | 策略模式 | `RegistrationPolicy` 抽象 + 直接 / 审核 / 年级限定实现，服务只依赖抽象 |
| 年级限定 | 策略子类 | `GradeLimitedDirectPolicy` 继承直接策略，只增加年级准入判断，`RegistrationService` 零修改 |
| 通知与业务解耦 | 观察者模式 | 报名事件发布到 `EventBus`；站内消息与模拟邮件各自订阅 |
| 邮件失败 | 独立提交 + 留痕 | `EmailLog(status=failed)` 记录错误，不回滚报名 |
| 重复通知 | 幂等键 | `Message.dedup_key`、`EmailLog.dedup_key` 唯一约束 |
| 名额检查位置 | 策略 + 服务分工 | 直接/年级限定的名额在策略内判断；审批名额由服务层复查 |

设计细节、UML 类图、时序图与 SOLID 分析见 [docs/设计说明.md](docs/设计说明.md)。

## 技术栈

| 层次 | 技术 | 说明 |
| --- | --- | --- |
| Web 框架 | Flask 3.1 | 应用工厂、Blueprint、Jinja2 模板 |
| ORM | SQLAlchemy 2.0 + Flask-SQLAlchemy 3.1 | 模型与查询 |
| 数据库 | SQLite 3 | 零配置本地持久化 |
| 认证 | Flask Session | 演示用固定账号，无注册与复杂权限 |
| 测试 | pytest 8.4 | 42 条：C1—C10、CR-01、CR-02、策略/事件/校验 |
| 设计图 | matplotlib | 用例图、类图、时序图脚本化生成 |

## 目录结构

```text
campus_event/
├── app/
│   ├── __init__.py            # 应用工厂、模板过滤器、错误页
│   ├── config.py              # 数据库路径与密钥配置
│   ├── extensions.py          # SQLAlchemy 实例、SQLite 外键开关
│   ├── models.py              # Account / Student / Activity / Registration / Message / EmailLog
│   ├── security.py            # 登录态与角色装饰器
│   ├── domain/
│   │   ├── enums.py           # 报名状态、策略类型等常量
│   │   ├── policy.py          # 策略模式：报名规则（含年级限定）
│   │   └── events.py          # 领域事件与事件总线
│   ├── services/
│   │   ├── activity_service.py
│   │   ├── registration_service.py
│   │   ├── statistics.py
│   │   ├── notifications.py   # 观察者：写站内消息
│   │   ├── email.py           # CR-02：MockEmailSender
│   │   └── email_observer.py  # CR-02：邮件通知观察者
│   ├── views/                 # 认证 / 活动 / 报名 / 消息 / 管理员
│   ├── templates/             # 页面模板
│   └── static/css/style.css
├── scripts/
│   ├── init_db.py             # 建表 + 演示数据
│   ├── migrate_v2.py          # 既有库迁移（grade + email_log）
│   └── seed_change_demo.py    # 既有库补年级限定演示活动
├── tests/                     # pytest 测试
├── docs/                      # 设计说明、图表、测试证据与实验报告
├── wsgi.py                    # 生产 WSGI 入口（gunicorn）
├── Dockerfile                 # 容器镜像
├── docker-compose.yml         # 一键部署（含 SQLite 数据卷）
├── deploy/                    # Nginx 与 systemd 示例
├── run.py                     # 本地启动入口
├── requirements.txt
├── AI_DEV_LOG.md
└── README.md
```

## 快速开始

要求 Python 3.10+。

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
python scripts/init_db.py --reset      # 建表并写入演示数据
python run.py
```

浏览器访问 <http://127.0.0.1:5000>。

> 默认数据库位于 `data/campus_event.db`，可通过环境变量 `DATABASE_URL` 指定其他 SQLite 路径。
> 端口被占用时使用 `PORT=5001 python run.py`（Windows PowerShell：`$env:PORT=5001; python run.py`）。

### 演示账号（密码均为 `123456`）

| 角色 | 用户名 | 说明 |
| --- | --- | --- |
| 管理员 | `admin` | 发布/编辑/下架活动、审批报名、查看模拟邮件 |
| 学生·大二 | `s2024001` | 张明（可报名年级限定活动） |
| 学生·大三 | `s2024002` | 李雪（可报名年级限定活动） |
| 学生·大四 | `s2024003` | 王浩（年级限定活动会被拒绝） |
| 学生·大一 | `s2024004` | 陈静（年级限定活动会被拒绝） |

## 部署到公网（云服务器）

提交作业要求提供可公网访问的地址。以下两种方式任选其一，均使用 gunicorn 运行、SQLite 持久化，数据文件位于 `data/campus_event.db`。

### 前置准备

- 在云服务器安全组放行端口（示例 `8000`；若用 Nginx 反向代理则放行 `80`）。
- 生成随机 `SECRET_KEY`：

  ```bash
  python3 -c "import secrets; print(secrets.token_hex(32))"
  ```

- 将代码拉到服务器（公开仓库无需凭据）：

  ```bash
  git clone https://github.com/li1234666/campus_event.git
  cd campus_event
  ```

### 方式 A：Docker（推荐）

```bash
cp .env.example .env
# 编辑 .env，将 SECRET_KEY 替换为上面生成的随机值
docker compose up -d --build
```

浏览器访问 `http://<公网IP>:8000`。数据通过 `./data` 目录挂载持久化；更新代码后重新执行 `docker compose up -d --build` 即可。

### 方式 B：venv + gunicorn（服务器无 Docker 时）

```bash
sudo apt update && sudo apt install -y python3-venv
python3 -m venv .venv
.venv/bin/pip install -r requirements-server.txt
printf 'SECRET_KEY=%s\n' "$(python3 -c 'import secrets;print(secrets.token_hex(32))')" > .env
set -a && . ./.env && set +a
.venv/bin/python scripts/init_db.py
nohup .venv/bin/gunicorn --workers 2 --threads 4 --bind 0.0.0.0:8000 wsgi:app > app.log 2>&1 &
```

浏览器访问 `http://<公网IP>:8000`。如需开机自启与 80 端口访问，可安装 `deploy/campus-event.service` 到 systemd，并用 `deploy/nginx.conf` 做反向代理。

### 验证与运维

- 本机自检：`curl -I http://127.0.0.1:8000/login`
- 公网验证：浏览器打开 `http://<公网IP>:8000/login`，用上面的演示账号登录
- 数据备份：直接复制 `data/campus_event.db`
- 安全提示：演示账号密码固定，公网演示环境不要存放真实个人信息；当前未配置 HTTPS，如需 HTTPS 可在 Nginx 上配置证书

### 从 baseline-v1 升级到 change-v2（已有数据）

```bash
git pull
set -a && . ./.env && set +a
.venv/bin/python scripts/migrate_v2.py      # 补 student.grade 与 email_log 表
.venv/bin/python scripts/seed_change_demo.py  # 补年级限定演示活动
sudo systemctl restart campus-event          # 若使用 systemd
```

迁移不会删除既有报名与消息；`data/campus_event.db` 仍是唯一数据文件。

## 运行测试

```bash
pytest
```

测试覆盖实验指导书 3.5 节的 C1—C10，以及 CR-01（年级限定）、CR-02（模拟邮件）、策略判定、事件去重与失败留痕、表单校验、权限与页面渲染，共 **42 条**。测试使用独立临时 SQLite 数据库，不会影响演示数据。证据见 `docs/evidence/`，逐条回归见 `docs/回归测试表_change-v2.md`。

## 验收用例对照（C1—C10）

| 用例 | 场景 | 自动化测试 |
| --- | --- | --- |
| C1 | 管理员创建直接报名活动（容量 2） | `tests/test_acceptance.py::test_C1_*` |
| C2 | 学生报名直接报名活动自动通过并通知 | `tests/test_acceptance.py::test_C2_*` |
| C3 | 重复报名被拒绝 | `tests/test_acceptance.py::test_C3_*` |
| C4 | 名额满后再次报名失败 | `tests/test_acceptance.py::test_C4_*` |
| C5 | 审核型报名进入待审核 | `tests/test_acceptance.py::test_C5_*` |
| C6 | 管理员批准并生成通知 | `tests/test_acceptance.py::test_C6_*` |
| C7 | 管理员拒绝并生成通知 | `tests/test_acceptance.py::test_C7_*` |
| C8 | 批准时名额已满则失败 | `tests/test_acceptance.py::test_C8_*` |
| C9 | 取消待审核/已通过报名，统计同步 | `tests/test_acceptance.py::test_C9_*` |
| C10 | 重启后数据保持一致 | `tests/test_acceptance.py::test_C10_*` |

### 变更验收（CR-01 / CR-02）

| 用例 | 场景 | 自动化测试 |
| --- | --- | --- |
| CR1-01/02 | 大二、大三报名年级限定活动通过 | `tests/test_cr01_grade.py` |
| CR1-03/04 | 大一、大四被拒绝并提示 | `tests/test_cr01_grade.py` |
| CR2-01/02 | 报名通过、审核通过/拒绝：站内 + 邮件 | `tests/test_cr02_email.py` |
| CR2-03 | 邮件失败：报名正确 + failed 日志 | `tests/test_cr02_email.py` |
| CR2-04 | 重复事件只发一封邮件 | `tests/test_cr02_email.py` |

## 版本与交付

- `baseline-v1`：初始版本（P2-F01—F08、C1—C10、28 条测试）。
- `change-v2`：CR-01（年级限定）+ CR-02（模拟邮件），42 条测试。
- 变更单：[docs/变更单_CR-01_CR-02.md](docs/变更单_CR-01_CR-02.md)
- 变更影响分析：[docs/变更影响分析.md](docs/变更影响分析.md)
- 设计说明（含 UML 图）：[docs/设计说明.md](docs/设计说明.md)
- 回归测试表：[docs/回归测试表_change-v2.md](docs/回归测试表_change-v2.md)
- 可维护性对比：[docs/可维护性对比.md](docs/可维护性对比.md)
- 初始版本报告：[docs/实验二_校园活动报名与管理系统_实验报告.docx](docs/实验二_校园活动报名与管理系统_实验报告.docx)
- 变更分析报告：[docs/实验二_需求变更_CR-01_CR-02_报告.docx](docs/实验二_需求变更_CR-01_CR-02_报告.docx)
- 测试证据：[docs/evidence/pytest-baseline-v1.txt](docs/evidence/pytest-baseline-v1.txt)、[docs/evidence/pytest-change-v2.txt](docs/evidence/pytest-change-v2.txt)

## 已知限制

- 演示用固定账号与明文密码约定，未实现注册、找回密码与细粒度权限。
- SQLite 单文件写锁，未针对高并发报名做行级锁或分布式事务。
- 邮件为 `MockEmailSender` 模拟发送，不接真实 SMTP；邮件失败只留痕，不做重试。
- 年级字段需要一次性迁移，迁移脚本按学号补齐演示数据；生产环境应通过正式迁移工具管理。
