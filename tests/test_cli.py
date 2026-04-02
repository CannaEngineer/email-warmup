from typer.testing import CliRunner
from unittest.mock import patch
from warmup import app
import json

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
