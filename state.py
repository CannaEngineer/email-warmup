import json
import base64
from pathlib import Path

WARMUP_DIR = Path.home() / ".warmup"


def sanitize_email(email: str) -> str:
    return email.replace("@", "_at_").replace(".", "_")


def config_path(email: str) -> Path:
    WARMUP_DIR.mkdir(parents=True, exist_ok=True)
    return WARMUP_DIR / f"{sanitize_email(email)}.json"


def save_config(config: dict) -> None:
    path = config_path(config["email"])
    path.write_text(json.dumps(config, indent=2))


def load_config(email: str) -> dict | None:
    path = config_path(email)
    if not path.exists():
        return None
    return json.loads(path.read_text())


def list_accounts() -> list[dict]:
    WARMUP_DIR.mkdir(parents=True, exist_ok=True)
    configs = []
    for f in WARMUP_DIR.glob("*.json"):
        try:
            configs.append(json.loads(f.read_text()))
        except json.JSONDecodeError:
            pass
    return configs


def delete_config(email: str) -> None:
    path = config_path(email)
    if path.exists():
        path.unlink()


def encode_password(password: str) -> str:
    return base64.b64encode(password.encode()).decode()


def decode_password(encoded: str) -> str:
    return base64.b64decode(encoded.encode()).decode()


def log_send(email: str, date_str: str, count: int) -> None:
    config = load_config(email)
    if config is None:
        raise ValueError(f"No config found for {email}")
    config["log"][date_str] = config["log"].get(date_str, 0) + count
    save_config(config)
