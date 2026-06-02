from __future__ import annotations

import os
import smtplib
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

from bizflow.paths import get_templates_dir


def _resolve(value):
    if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
        return os.environ.get(value[2:-1], "")
    return value


def process(config: dict) -> dict:
    smtp_user = _resolve(config["smtp_user"])
    smtp_password = _resolve(config["smtp_password"])

    env = Environment(loader=FileSystemLoader(str(get_templates_dir())))
    template = env.get_template(config.get("body_template", "email_body.html.j2"))
    body_html = template.render(**(config.get("body_vars", {})))

    msg = MIMEMultipart("alternative")
    msg["Subject"] = config["subject"]
    msg["From"] = smtp_user
    msg["To"] = ", ".join(config["to"])
    msg.attach(MIMEText(body_html, "html"))

    for att_path in config.get("attachments", []):
        path = Path(att_path)
        if path.exists():
            part = MIMEBase("application", "octet-stream")
            part.set_payload(path.read_bytes())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition", f"attachment; filename={path.name}"
            )
            msg.attach(part)

    try:
        with smtplib.SMTP(config["smtp_host"], config.get("smtp_port", 587)) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.sendmail(smtp_user, config["to"], msg.as_string())
        return {
            "files_processed": len(config.get("attachments", [])),
            "records_extracted": 0,
            "output": f"Email enviado a {', '.join(config['to'])}",
        }
    except Exception as exc:
        return {
            "files_processed": 0,
            "records_extracted": 0,
            "error": str(exc),
        }
