import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import AWS_ALLOWED_INSTANCE_TYPES
from validators.policy_validator import PolicyValidator


class MockEC2Adapter:
    def __init__(self, region_name: str, state_file: Path | None = None):
        self.region_name = region_name
        self.state_file = state_file or Path(__file__).resolve().parent.parent / "mock_ec2_state.json"
        self.policy_validator = PolicyValidator()
        self._instances = self._load_state()

    def _load_state(self) -> dict[str, dict[str, Any]]:
        if not self.state_file.exists():
            return {}

        try:
            with self.state_file.open("r", encoding="utf-8") as source:
                payload = json.load(source)
        except (json.JSONDecodeError, OSError):
            return {}

        return {instance["instance_id"]: instance for instance in payload if "instance_id" in instance}

    def _save_state(self) -> None:
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        with self.state_file.open("w", encoding="utf-8") as destination:
            json.dump(list(self._instances.values()), destination, indent=2, ensure_ascii=False)

    def _generate_instance_id(self) -> str:
        return f"i-{uuid.uuid4().hex[:10]}"

    def _build_tags(self, name: str, extra_tags: dict | None = None) -> list[dict[str, str]]:
        tags = [
            {"Key": "Name", "Value": name},
            {"Key": "ManagedBy", "Value": "mcp-server"},
        ]
        if extra_tags:
            tags.extend({"Key": str(key), "Value": str(value)} for key, value in extra_tags.items())
        return tags

    def _format_instance(self, instance: dict[str, Any]) -> dict[str, Any]:
        return {
            "instance_id": instance.get("instance_id"),
            "instance_type": instance.get("instance_type"),
            "state": instance.get("state"),
            "launch_time": instance.get("launch_time"),
            "public_ip": instance.get("public_ip"),
            "private_ip": instance.get("private_ip"),
            "availability_zone": instance.get("availability_zone"),
            "tags": instance.get("tags", {}),
        }

    def _validate_instance_type(self, instance_type: str) -> None:
        if instance_type not in AWS_ALLOWED_INSTANCE_TYPES:
            raise ValueError(
                f"Tipo de instancia no permitido: {instance_type}. "
                f"Use uno de: {', '.join(AWS_ALLOWED_INSTANCE_TYPES)}"
            )

    def _safe_instance_id(self, instance_id: str) -> None:
        if not re.fullmatch(r"i-[0-9a-fA-F]{8,17}", instance_id):
            raise ValueError(f"Instance ID inválido: {instance_id}")

    def get_instance_info(self, instance_id: str) -> dict[str, Any] | None:
        self.policy_validator.assert_action_allowed("ec2", "describe_instances")
        self._safe_instance_id(instance_id)
        return self._instances.get(instance_id)

    def list_instances(self, filters: list[dict] | None = None, max_results: int = 100) -> list[dict[str, Any]]:
        self.policy_validator.assert_action_allowed("ec2", "list_instances")
        instances = list(self._instances.values())[:max_results]
        return [self._format_instance(instance) for instance in instances]

    def create_instance(
        self,
        name: str,
        instance_type: str,
        image_id: str,
        key_name: str | None = None,
        subnet_id: str | None = None,
        security_group_ids: list[str] | None = None,
        extra_tags: dict | None = None,
        dry_run: bool = False,
    ) -> dict[str, Any]:
        self.policy_validator.assert_action_allowed("ec2", "create_instance")
        self._validate_instance_type(instance_type)

        instance_id = self._generate_instance_id()
        now_iso = datetime.now(timezone.utc).isoformat()

        instance = {
            "instance_id": instance_id,
            "instance_type": instance_type,
            "state": "running",
            "launch_time": now_iso,
            "public_ip": "127.0.0.1",
            "private_ip": "10.0.0.1",
            "availability_zone": f"{self.region_name}a",
            "tags": {tag["Key"]: tag["Value"] for tag in self._build_tags(name, extra_tags)},
            "image_id": image_id,
            "key_name": key_name,
            "subnet_id": subnet_id,
            "security_group_ids": security_group_ids or [],
            "dry_run": dry_run,
        }
        self._instances[instance_id] = instance
        self._save_state()
        return self._format_instance(instance)

    def terminate_instance(self, instance_id: str, dry_run: bool = False) -> dict[str, Any]:
        self.policy_validator.assert_action_allowed("ec2", "terminate_instance")
        self._safe_instance_id(instance_id)

        instance = self._instances.get(instance_id)
        if not instance:
            return {"instance_id": instance_id, "error": "Instance not found."}

        previous_state = instance.get("state")
        instance["state"] = "terminated"
        instance["dry_run"] = dry_run
        self._save_state()
        return {
            "instance_id": instance_id,
            "previous_state": previous_state,
            "current_state": "terminated",
        }

    def stop_instance(self, instance_id: str, dry_run: bool = False) -> dict[str, Any]:
        self.policy_validator.assert_action_allowed("ec2", "stop_instance")
        self._safe_instance_id(instance_id)

        instance = self._instances.get(instance_id)
        if not instance:
            return {"instance_id": instance_id, "error": "Instance not found."}

        previous_state = instance.get("state")
        instance["state"] = "stopped"
        instance["dry_run"] = dry_run
        self._save_state()
        return {
            "instance_id": instance_id,
            "previous_state": previous_state,
            "current_state": "stopped",
        }
    
    def start_instance(self, instance_id: str, dry_run: bool = False) -> dict[str, Any]:
        self.policy_validator.assert_action_allowed("ec2", "start_instance")
        self._safe_instance_id(instance_id)

        instance = self._instances.get(instance_id)
        if not instance:
            return {"instance_id": instance_id, "error": "Instance not found."}

        previous_state = instance.get("state")
        instance["state"] = "running"
        instance["dry_run"] = dry_run
        self._save_state()
        return {
            "instance_id": instance_id,
            "previous_state": previous_state,
            "current_state": "running",
        }