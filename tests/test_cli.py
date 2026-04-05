from typer.testing import CliRunner
from unittest.mock import patch, MagicMock
from warmup import app
import json
from datetime import date as real_date

runner = CliRunner()


def test_init_creates_config(tmp_path):
    with patch("warmup.WARMUP_DIR_OVERRIDE", tmp_path):
        with patch("state.WARMUP_DIR", tmp_path):
            result = runner.invoke(app, ["init"], input=(
                "mail.mxroute.com\n"   # smtp host
                "587\n"                 # smtp port
                "starttls\n"           # smtp mode
                "hello@example.com\n"  # email
                "secret\n"             # password
                "seed1@test.com,seed2@test.com\n"  # seed list
            ))
            assert result.exit_code == 0
            assert "Saved" in result.output or "configured" in result.output.lower()


def make_mock_datetime(today):
    """Helper: returns a mock for warmup.datetime with date.today() fixed."""
    mock_dt = MagicMock()
    mock_dt.date.today.return_value = today
    mock_dt.date.fromisoformat = real_date.fromisoformat
    return mock_dt


def test_run_sends_correct_batch(tmp_path):
    config = {
        "email": "run@test.com",
        "smtp_host": "mail.mxroute.com",
        "smtp_port": 587,
        "smtp_mode": "starttls",
        "password_b64": "cGFzc3dvcmQ=",
        "seed_list": ["s1@t.com", "s2@t.com", "s3@t.com", "s4@t.com", "s5@t.com"],
        "init_date": "2026-04-02",
        "log": {},
    }
    with patch("state.WARMUP_DIR", tmp_path):
        state_mod = __import__("state")
        state_mod.save_config(config)

        with patch("sender.send_one") as mock_send:
            with patch("warmup.datetime", make_mock_datetime(real_date(2026, 4, 2))):
                result = runner.invoke(app, ["run", "run@test.com"])

        assert result.exit_code == 0
        assert mock_send.call_count == 5  # day 1 = 5 emails
        assert "Sent" in result.output or "sent" in result.output.lower()


def test_run_skips_already_sent(tmp_path):
    config = {
        "email": "skip@test.com",
        "smtp_host": "h", "smtp_port": 587, "smtp_mode": "starttls",
        "password_b64": "", "seed_list": ["s@t.com"],
        "init_date": "2026-04-02",
        "log": {"2026-04-02": 5},
    }
    with patch("state.WARMUP_DIR", tmp_path):
        state_mod = __import__("state")
        state_mod.save_config(config)
        with patch("warmup.datetime", make_mock_datetime(real_date(2026, 4, 2))):
            result = runner.invoke(app, ["run", "skip@test.com"])
        assert "Already sent" in result.output


def test_run_skips_warmed_account(tmp_path):
    # Account past day 30 should be skipped
    config = {
        "email": "warmed@test.com",
        "smtp_host": "h", "smtp_port": 587, "smtp_mode": "starttls",
        "password_b64": "", "seed_list": ["s@t.com"],
        "init_date": "2026-03-01",  # 33 days ago from 2026-04-02
        "log": {"2026-03-30": 50},
    }
    with patch("state.WARMUP_DIR", tmp_path):
        state_mod = __import__("state")
        state_mod.save_config(config)
        with patch("warmup.datetime", make_mock_datetime(real_date(2026, 4, 2))):
            result = runner.invoke(app, ["run", "warmed@test.com"])
        assert "warmed" in result.output.lower() or "Already warmed" in result.output


def test_status_shows_accounts(tmp_path):
    config = {
        "email": "status@test.com",
        "smtp_host": "h", "smtp_port": 587, "smtp_mode": "starttls",
        "password_b64": "", "seed_list": ["s@t.com"],
        "init_date": "2026-04-02", "log": {"2026-04-02": 5},
    }
    with patch("state.WARMUP_DIR", tmp_path):
        state_mod = __import__("state")
        state_mod.save_config(config)
        with patch("warmup.datetime", make_mock_datetime(real_date(2026, 4, 3))):
            result = runner.invoke(app, ["status"])
        assert "status@test.com" in result.output


def test_accounts_lists_emails(tmp_path):
    config = {
        "email": "acct@test.com",
        "smtp_host": "h", "smtp_port": 587, "smtp_mode": "starttls",
        "password_b64": "", "seed_list": [],
        "init_date": "2026-04-02", "log": {},
    }
    with patch("state.WARMUP_DIR", tmp_path):
        state_mod = __import__("state")
        state_mod.save_config(config)
        result = runner.invoke(app, ["accounts"])
        assert "acct@test.com" in result.output


def test_log_send_accumulates_on_force(tmp_path):
    # log_send should accumulate when called twice (--force re-send)
    config = {
        "email": "force@test.com",
        "smtp_host": "h", "smtp_port": 587, "smtp_mode": "starttls",
        "password_b64": "", "seed_list": ["s@t.com"],
        "init_date": "2026-04-02", "log": {"2026-04-02": 5},
    }
    with patch("state.WARMUP_DIR", tmp_path):
        state_mod = __import__("state")
        state_mod.save_config(config)
        state_mod.log_send("force@test.com", "2026-04-02", 5)
        loaded = state_mod.load_config("force@test.com")
        assert loaded["log"]["2026-04-02"] == 10  # 5 original + 5 accumulated


def test_remove_deletes_account(tmp_path):
    config = {
        "email": "del@test.com",
        "smtp_host": "h", "smtp_port": 587, "smtp_mode": "starttls",
        "password_b64": "", "seed_list": [],
        "init_date": "2026-04-02", "log": {},
    }
    with patch("state.WARMUP_DIR", tmp_path):
        state_mod = __import__("state")
        state_mod.save_config(config)
        result = runner.invoke(app, ["remove", "del@test.com"], input="y\n")
        assert result.exit_code == 0
        assert state_mod.load_config("del@test.com") is None
