import json
import pytest
from pathlib import Path
from unittest.mock import patch
import state


def test_sanitize_email():
    assert state.sanitize_email("hello@example.com") == "hello_at_example_com"


def test_config_path(tmp_path):
    with patch("state.WARMUP_DIR", tmp_path):
        path = state.config_path("hello@example.com")
        assert path == tmp_path / "hello_at_example_com.json"


def test_save_and_load_config(tmp_path):
    with patch("state.WARMUP_DIR", tmp_path):
        config = {
            "email": "hello@example.com",
            "smtp_host": "mail.mxroute.com",
            "smtp_port": 587,
            "smtp_mode": "starttls",
            "password_b64": "cGFzc3dvcmQ=",
            "seed_list": ["a@b.com"],
            "init_date": "2026-04-02",
            "log": {},
        }
        state.save_config(config)
        loaded = state.load_config("hello@example.com")
        assert loaded["email"] == "hello@example.com"
        assert loaded["smtp_host"] == "mail.mxroute.com"


def test_load_config_missing(tmp_path):
    with patch("state.WARMUP_DIR", tmp_path):
        assert state.load_config("nobody@example.com") is None


def test_list_accounts(tmp_path):
    with patch("state.WARMUP_DIR", tmp_path):
        for email in ["a@b.com", "c@d.com"]:
            state.save_config({
                "email": email, "smtp_host": "h", "smtp_port": 587,
                "smtp_mode": "starttls", "password_b64": "", "seed_list": [],
                "init_date": "2026-04-02", "log": {}
            })
        accounts = state.list_accounts()
        assert len(accounts) == 2


def test_delete_config(tmp_path):
    with patch("state.WARMUP_DIR", tmp_path):
        state.save_config({
            "email": "del@test.com", "smtp_host": "h", "smtp_port": 587,
            "smtp_mode": "starttls", "password_b64": "", "seed_list": [],
            "init_date": "2026-04-02", "log": {}
        })
        state.delete_config("del@test.com")
        assert state.load_config("del@test.com") is None


def test_encode_decode_password():
    encoded = state.encode_password("mysecret")
    assert state.decode_password(encoded) == "mysecret"


def test_log_send(tmp_path):
    with patch("state.WARMUP_DIR", tmp_path):
        config = {
            "email": "log@test.com", "smtp_host": "h", "smtp_port": 587,
            "smtp_mode": "starttls", "password_b64": "", "seed_list": [],
            "init_date": "2026-04-02", "log": {}
        }
        state.save_config(config)
        state.log_send("log@test.com", "2026-04-02", 5)
        loaded = state.load_config("log@test.com")
        assert loaded["log"]["2026-04-02"] == 5
