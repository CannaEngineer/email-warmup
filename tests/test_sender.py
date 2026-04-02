import pytest
from unittest.mock import patch, MagicMock
import sender


def make_config(smtp_mode="starttls"):
    return {
        "email": "from@example.com",
        "smtp_host": "mail.mxroute.com",
        "smtp_port": 587,
        "smtp_mode": smtp_mode,
        "password_b64": "cGFzc3dvcmQ=",  # "password"
    }


def test_send_one_starttls_calls_smtp(monkeypatch):
    mock_smtp = MagicMock()
    mock_smtp_instance = MagicMock()
    mock_smtp.return_value.__enter__ = MagicMock(return_value=mock_smtp_instance)
    mock_smtp.return_value.__exit__ = MagicMock(return_value=False)

    with patch("sender.smtplib.SMTP", mock_smtp):
        sender.send_one(make_config("starttls"), "to@example.com", "Hi", "Body text")

    mock_smtp.assert_called_once_with("mail.mxroute.com", 587, timeout=10)
    mock_smtp_instance.starttls.assert_called_once()
    mock_smtp_instance.login.assert_called_once_with("from@example.com", "password")
    mock_smtp_instance.sendmail.assert_called_once()


def test_send_one_ssl_calls_smtp_ssl(monkeypatch):
    mock_smtp = MagicMock()
    mock_smtp_instance = MagicMock()
    mock_smtp.return_value.__enter__ = MagicMock(return_value=mock_smtp_instance)
    mock_smtp.return_value.__exit__ = MagicMock(return_value=False)

    with patch("sender.smtplib.SMTP_SSL", mock_smtp):
        sender.send_one(make_config("ssl"), "to@example.com", "Hi", "Body text")

    mock_smtp.assert_called_once_with("mail.mxroute.com", 587, timeout=10)
    mock_smtp_instance.login.assert_called_once()


def test_send_one_retries_on_timeout():
    call_count = 0

    def failing_smtp(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        raise TimeoutError("timeout")

    with patch("sender.smtplib.SMTP", failing_smtp):
        with pytest.raises(sender.SendError, match="timed out"):
            sender.send_one(make_config("starttls"), "to@example.com", "Hi", "Body")

    assert call_count == 2  # tried twice


def test_send_one_raises_send_error_on_auth_failure():
    import smtplib

    mock_smtp = MagicMock()
    mock_instance = MagicMock()
    mock_instance.login.side_effect = smtplib.SMTPAuthenticationError(535, b"auth fail")
    mock_smtp.return_value.__enter__ = MagicMock(return_value=mock_instance)
    mock_smtp.return_value.__exit__ = MagicMock(return_value=False)

    with patch("sender.smtplib.SMTP", mock_smtp):
        with pytest.raises(sender.SendError, match="Authentication failed"):
            sender.send_one(make_config("starttls"), "to@example.com", "Hi", "Body")
