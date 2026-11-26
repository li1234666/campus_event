"""CR-02：模拟邮件发送器。

教学环境不接入真实邮件服务器；发送结果写入 EmailLog，记录收件人、
主题、内容、状态、错误与时间。通过配置 EMAIL_SIMULATE_FAILURE 可模拟失败。
"""
from flask import current_app

from ..extensions import db
from ..models import EmailLog


class MockEmailSender:
    def send(self, *, recipient: str, subject: str, content: str, dedup_key: str) -> EmailLog:
        failed = bool(current_app.config.get("EMAIL_SIMULATE_FAILURE", False))
        log = EmailLog(
            recipient=recipient,
            subject=subject,
            content=content,
            status="failed" if failed else "sent",
            error="模拟邮件服务器不可用" if failed else "",
            dedup_key=dedup_key,
        )
        db.session.add(log)
        db.session.commit()
        return log
