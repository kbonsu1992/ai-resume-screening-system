import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from app.config import settings


class EmailNotConfiguredError(Exception):
    pass


def is_email_configured() -> bool:
    return bool(settings.smtp_host and settings.smtp_from_email)


def send_rejection_email(
    to_email: str,
    job_title: str | None = None,
    missing_keywords: list[str] | None = None,
) -> None:
    if not is_email_configured():
        raise EmailNotConfiguredError("SMTP is not configured.")

    position = job_title or "the position"
    subject = settings.rejection_email_subject.replace("{job_title}", position)

    missing_line = ""
    if missing_keywords:
        missing_line = (
            "\n\nOur automated review noted that your resume did not reflect "
            f"the following required qualifications: {', '.join(missing_keywords)}."
        )

    body = f"""Dear Applicant,

Thank you for your interest in {position} and for taking the time to apply.

After reviewing your application, we will not be moving forward with your candidacy at this time.{missing_line}

We encourage you to apply for future openings that align with your experience.

Best regards,
{settings.smtp_from_name}
"""

    msg = MIMEMultipart()
    msg["From"] = f"{settings.smtp_from_name} <{settings.smtp_from_email}>"
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain", "utf-8"))

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=30) as server:
        if settings.smtp_use_tls:
            server.starttls()
        if settings.smtp_user and settings.smtp_password:
            server.login(settings.smtp_user, settings.smtp_password)
        server.sendmail(settings.smtp_from_email, [to_email], msg.as_string())
