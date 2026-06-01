import json
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
POLICIES_FILE = BASE_DIR / "validators" / "policies.json"

AWS_REGION = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-west-2"))
AWS_DEFAULT_AMI = os.getenv("AWS_DEFAULT_AMI", os.getenv("AWS_DEFAULT_AMI_ID", ""))
AWS_DEFAULT_INSTANCE_TYPE = os.getenv("AWS_DEFAULT_INSTANCE_TYPE", "t4g.micro")
AWS_DEFAULT_KEY_NAME = os.getenv("AWS_DEFAULT_KEY_NAME", "")
AWS_DEFAULT_SECURITY_GROUP = os.getenv("AWS_DEFAULT_SECURITY_GROUP", "")
AWS_DEFAULT_SUBNET_ID = os.getenv("AWS_DEFAULT_SUBNET_ID", "")
AWS_ALLOWED_INSTANCE_TYPES = tuple(
    os.getenv("AWS_ALLOWED_INSTANCE_TYPES", "t3.micro,t3.small,t3.medium,t4g.micro").split(",")
)

AWS_SIMULATE = os.getenv("AWS_SIMULATE", "true").strip().lower() in ("1", "true", "yes")
MOCK_EC2_STATE_FILE = BASE_DIR / "mock_ec2_state.json"


def load_policies():
    try:
        with POLICIES_FILE.open("r", encoding="utf-8") as policies_file:
            return json.load(policies_file)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"Políticas no encontradas en {POLICIES_FILE}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"JSON inválido en {POLICIES_FILE}: {exc}") from exc
