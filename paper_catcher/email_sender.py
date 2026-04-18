from __future__ import annotations

import smtplib
from email.mime.text import MIMEText


def send_markdown_email(
    smtp_host: str,
    smtp_port: int,
    smtp_user: str,
    smtp_password: str,
    use_tls: bool,
    sender: str,
    receivers: tuple[str, ...],
    subject: str,
    markdown_body: str,
) -> None:
    if not smtp_host or not sender or not receivers:
        raise ValueError("SMTP_HOST, EMAIL_FROM or EMAIL_TO is missing")

    msg = MIMEText(markdown_body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = ", ".join(receivers)

    with smtplib.SMTP(smtp_host, smtp_port, timeout=30) as server:
        if use_tls:
            server.starttls()
        if smtp_user and smtp_password:
            server.login(smtp_user, smtp_password)
        server.sendmail(sender, list(receivers), msg.as_string())
