import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
POLICIES_FILE = BASE_DIR / "validators" / "policies.json"

AWS_REGION = os.getenv("AWS_REGION", "us-west-2")
AWS_DEFAULT_AMI = os.getenv("AWS_DEFAULT_AMI", "")
AWS_ALLOWED_INSTANCE_TYPES = tuple(
    os.getenv("AWS_ALLOWED_INSTANCE_TYPES", "t3.micro,t3.small,t3.medium,t4g.micro").split(",")
)

AWS_SIMULATE = os.getenv("AWS_SIMULATE", "false").strip().lower() in ("1", "true", "yes")
MOCK_EC2_STATE_FILE = BASE_DIR / "mock_ec2_state.json"

AI_PROVIDER = os.getenv("AI_PROVIDER", "").strip().lower()
AI_API_KEY = os.getenv("AI_API_KEY", "").strip()
AI_ENDPOINT = os.getenv("AI_ENDPOINT", "").strip()
AI_DEFAULT_MODEL = os.getenv("AI_DEFAULT_MODEL", "gpt-3.5-turbo").strip()
AI_REQUEST_TIMEOUT_SECONDS = float(os.getenv("AI_REQUEST_TIMEOUT_SECONDS", "10"))


def load_policies():
    try:
        with POLICIES_FILE.open("r", encoding="utf-8") as policies_file:
            return json.load(policies_file)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Políticas no encontradas en {POLICIES_FILE}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON inválido en {POLICIES_FILE}: {exc}") from exc
