import smtplib
import time
from email.mime.text import MIMEText
from state import decode_password


class SendError(Exception):
    pass


def send_one(config: dict, to_addr: str, subject: str, body: str) -> None:
    password = decode_password(config["password_b64"])
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = config["email"]
    msg["To"] = to_addr

    attempts = 0
    while attempts < 2:
        try:
            if config["smtp_mode"] == "ssl":
                _send_ssl(config, password, msg)
            else:
                _send_starttls(config, password, msg)
            return
        except smtplib.SMTPAuthenticationError:
            raise SendError(
                f"Authentication failed for {config['email']}. "
                "Run `warmup init` to update your credentials."
            )
        except (TimeoutError, OSError):
            attempts += 1
            if attempts >= 2:
                raise SendError(
                    f"Connection to {config['smtp_host']} timed out after 2 attempts. "
                    "Check your network and SMTP host."
                )
            time.sleep(1)


def _send_starttls(config: dict, password: str, msg: MIMEText) -> None:
    with smtplib.SMTP(config["smtp_host"], config["smtp_port"], timeout=10) as smtp:
        smtp.starttls()
        smtp.login(config["email"], password)
        smtp.sendmail(config["email"], msg["To"], msg.as_string())


def _send_ssl(config: dict, password: str, msg: MIMEText) -> None:
    with smtplib.SMTP_SSL(config["smtp_host"], config["smtp_port"], timeout=10) as smtp:
        smtp.login(config["email"], password)
        smtp.sendmail(config["email"], msg["To"], msg.as_string())
