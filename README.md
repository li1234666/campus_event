# CampusEvent · 校园活动报名与管理系统

> 《软件工程》实验二 · 基于设计模式的校园活动报名与管理系统
>
> Flask 3 + SQLite + SQLAlchemy 2 + pytest

CampusEvent 是一个校园活动报名系统：管理员发布活动、审批报名，学生浏览活动、报名与取消，报名结果通过站内消息通知。系统以**策略模式**表达可变化的报名规则，以**观察者模式（领域事件 + 事件总线）**解耦报名业务与通知机制，初始版本已通过 C1—C10 验收用例与 28 条自动化测试。

## 功能清单（初始版 baseline-v1）

- **活动管理**：管理员创建、编辑、下架活动，设置名称、类别、时间、地点、人数上限与报名方式。
- **活动浏览**：学生按名称、类别与报名方式筛选活动，查看详情与名额情况。
- **直接报名**：名额充足时提交即通过，并写入站内消息。
- **审核报名**：提交后进入待审核，管理员批准或拒绝；批准时再次检查剩余名额。
- **报名约束**：活动开始后不可报名/取消；同一活动禁止重复有效报名；已通过名额满后不可再批准。
- **状态管理**：待审核 / 已通过 / 已拒绝 / 已取消，取消与拒绝记录保留历史。
- **站内通知**：报名与审核结果写入消息列表，支持未读计数与已读标记。
- **统计**：按活动查看已通过数、待审核数与剩余名额。
- **持久化**：SQLite 本地存储，重启服务后数据不变。
- **软删除**：删除活动仅下架，报名与消息历史保留。

## 设计模式与关键决策

| 关注点 | 方案 | 说明 |
| --- | --- | --- |
| 报名规则变化 | 策略模式 | `RegistrationPolicy` 抽象 + `DirectRegistrationPolicy` / `ReviewRegistrationPolicy`，服务只依赖抽象 |
| 通知与业务解耦 | 观察者模式 | 报名事件发布到 `EventBus`，`NotificationObserver` 负责写站内消息 |
| 通知失败 | 事务边界 + 失败留痕 | 业务事务先提交，观察者独立提交；失败写入 `event_failure` 表，不吞异常 |
| 重复通知 | 幂等键 | `Message.dedup_key` 唯一约束保证同一事件只通知一次 |
| 名额检查位置 | 策略 + 服务分工 | 直接报名的名额是“准入条件”（策略内判断）；审批名额是“审批约束”（服务层统一复查） |

设计细节、UML 类图、时序图与 SOLID 分析见 [docs/设计说明.md](docs/设计说明.md)。

## 技术栈

| 层次 | 技术 | 说明 |
| --- | --- | --- |
| Web 框架 | Flask 3.1 | 应用工厂、Blueprint、Jinja2 模板 |
| ORM | SQLAlchemy 2.0 + Flask-SQLAlchemy 3.1 | 模型与查询 |
| 数据库 | SQLite 3 | 零配置本地持久化 |
| 认证 | Flask Session | 演示用固定账号，无注册与复杂权限 |
| 测试 | pytest 8.4 | 验收测试 C1—C10 + 策略/事件/校验单元测试 |
| 设计图 | matplotlib | 用例图、类图、时序图脚本化生成 |

## 目录结构

```text
campus_event/
├── app/
│   ├── __init__.py            # 应用工厂、模板过滤器、错误页
│   ├── config.py              # 数据库路径与密钥配置
│   ├── extensions.py          # SQLAlchemy 实例、SQLite 外键开关
│   ├── models.py              # Account / Student / Activity / Registration / Message
│   ├── security.py            # 登录态与角色装饰器
│   ├── domain/
│   │   ├── enums.py           # 报名状态、策略类型等常量
│   │   ├── policy.py          # 策略模式：报名规则
│   │   └── events.py          # 领域事件与事件总线
│   ├── services/
│   │   ├── activity_service.py
│   │   ├── registration_service.py
│   │   ├── statistics.py
│   │   └── notifications.py   # 观察者：写站内消息
│   ├── views/                 # 认证 / 活动 / 报名 / 消息蓝图
│   ├── templates/             # 页面模板
│   └── static/css/style.css
├── scripts/init_db.py         # 建表 + 演示数据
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
| 管理员 | `admin` | 发布/编辑/下架活动、审批报名 |
| 学生 | `s2024001` | 张明 |
| 学生 | `s2024002` | 李雪 |
| 学生 | `s2024003` | 王浩 |
| 学生 | `s2024004` | 陈静 |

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

## 运行测试

```bash
pytest
```

测试覆盖实验指导书 3.5 节的 C1—C10 验收用例，以及策略判定、事件去重与失败留痕、表单校验、权限与页面渲染。测试使用独立临时 SQLite 数据库，不会影响演示数据。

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

## 版本与交付

- `baseline-v1`：实验二第一周初始版本（需求 P2-F01—F08、C1—C10 验收通过、28 条自动化测试）。
- 设计说明（含 UML 图）：[docs/设计说明.md](docs/设计说明.md)
- 测试证据：[docs/evidence/pytest-baseline-v1.txt](docs/evidence/pytest-baseline-v1.txt)
- 实验报告：[docs/实验二_校园活动报名与管理系统_实验报告.docx](docs/实验二_校园活动报名与管理系统_实验报告.docx)
- 下一阶段：等待教师发布需求变更单后，完成变更影响分析、分支实现与回归测试（对应实验二第二周任务）。

## 已知限制

- 演示用固定账号与明文密码约定，未实现注册、找回密码与细粒度权限。
- SQLite 单文件写锁，未针对高并发报名做行级锁或分布式事务；报告中将此列为已知限制。
- 站内消息为同步写入，未引入消息队列与重试队列（实验二范围外）。
