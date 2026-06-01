import re
from config import AWS_ALLOWED_INSTANCE_TYPES
from validators.policy_validator import PolicyValidator

class EC2Adapter:
    def __init__(self, region_name: str):
        self.region_name = region_name
        try:
            import boto3
        except ImportError as exc:
            raise ImportError(
                "boto3 is required for EC2Adapter. Install boto3 or set AWS_SIMULATE=true to use MockEC2Adapter."
            ) from exc
        self.ec2_client = boto3.client("ec2", region_name=region_name)
        self.policy_validator = PolicyValidator()


    def _safe_instance_id(self, instance_id: str):
        if not re.fullmatch(r"i-[0-9a-fA-F]{8,17}", instance_id):
            raise ValueError(f"Instance ID inválido: {instance_id}")

    def _build_tags(self, name: str, extra_tags: dict | None = None):
        if not name or len(name) > 255:
            raise ValueError("El nombre de la instancia debe tener entre 1 y 255 caracteres.")

        tags = [
            {"Key": "Name", "Value": name},
            {"Key": "ManagedBy", "Value": "mcp-server"}
        ]
        if extra_tags:
            tags.extend({"Key": str(key), "Value": str(value)} for key, value in extra_tags.items())
        return tags

    def _format_instance(self, instance: dict) -> dict:
        return {
            "instance_id": instance.get("InstanceId"),
            "instance_type": instance.get("InstanceType"),
            "state": instance.get("State", {}).get("Name"),
            "launch_time": instance.get("LaunchTime").isoformat() if instance.get("LaunchTime") else None,
            "public_ip": instance.get("PublicIpAddress"),
            "private_ip": instance.get("PrivateIpAddress"),
            "availability_zone": instance.get("Placement", {}).get("AvailabilityZone"),
            "tags": {tag["Key"]: tag["Value"] for tag in instance.get("Tags", [])}
        }

    def _execute(self, operation, **kwargs):
        try:
            from botocore.exceptions import ClientError
        except ImportError as exc:
            raise ImportError(
                "botocore is required for EC2Adapter error handling. Install boto3/botocore or use AWS_SIMULATE=true."
            ) from exc

        try:
            return operation(**kwargs)
        except ClientError as error:
            error_code = error.response.get("Error", {}).get("Code")
            if error_code == "DryRunOperation":
                return {
                    "DryRun": True,
                    "Message": error.response["Error"].get("Message")
                }
            raise

    def get_instance_info(self, instance_id: str):
        self.policy_validator.assert_action_allowed("ec2", "describe_instances")
        self._safe_instance_id(instance_id)

        response = self._execute(
            self.ec2_client.describe_instances,
            InstanceIds=[instance_id]
        )
        reservations = response.get("Reservations", [])
        if not reservations:
            return None
        return self._format_instance(reservations[0]["Instances"][0])

    def list_instances(self, filters: list[dict] | None = None, max_results: int = 100):
        self.policy_validator.assert_action_allowed("ec2", "list_instances")

        paginator = self.ec2_client.get_paginator("describe_instances")
        response_iterator = paginator.paginate(
            Filters=filters or [],
            PaginationConfig={"MaxItems": max_results, "PageSize": 50}
        )

        instances = []
        for page in response_iterator:
            for reservation in page.get("Reservations", []):
                for instance in reservation.get("Instances", []):
                    instances.append(self._format_instance(instance))
        return instances

    def create_instance(
        self,
        name: str,
        instance_type: str,
        image_id: str,
        key_name: str | None = None,
        subnet_id: str | None = None,
        security_group_ids: list[str] | None = None,
        extra_tags: dict | None = None,
        min_count: int = 1,
        max_count: int = 1,
        dry_run: bool = False,
    ):
        self.policy_validator.assert_action_allowed("ec2", "create_instance")
        self._validate_instance_type(instance_type)

        tag_specifications = [
            {
                "ResourceType": "instance",
                "Tags": self._build_tags(name, extra_tags)
            }
        ]

        params = {
            "ImageId": image_id,
            "InstanceType": instance_type,
            "MinCount": min_count,
            "MaxCount": max_count,
            "TagSpecifications": tag_specifications,
            "DryRun": dry_run,
        }

        if key_name:
            params["KeyName"] = key_name
        if subnet_id:
            params["SubnetId"] = subnet_id
        if security_group_ids:
            params["SecurityGroupIds"] = security_group_ids

        response = self._execute(self.ec2_client.run_instances, **params)
        instances = response.get("Instances", [])
        if not instances:
            return response
        return self._format_instance(instances[0])

    def terminate_instance(self, instance_id: str, dry_run: bool = False):
        self.policy_validator.assert_action_allowed("ec2", "terminate_instance")
        self._safe_instance_id(instance_id)

        response = self._execute(
            self.ec2_client.terminate_instances,
            InstanceIds=[instance_id],
            DryRun=dry_run,
        )
        terminations = response.get("TerminatingInstances", [])
        if not terminations:
            return response
        transition = terminations[0]
        return {
            "instance_id": transition.get("InstanceId"),
            "previous_state": transition.get("PreviousState", {}).get("Name"),
            "current_state": transition.get("CurrentState", {}).get("Name"),
        }

    def _validate_instance_type(self, instance_type: str):
        if instance_type not in AWS_ALLOWED_INSTANCE_TYPES:
            raise ValueError(
                f"Tipo de instancia no permitido: {instance_type}. "
                f"Use uno de: {', '.join(AWS_ALLOWED_INSTANCE_TYPES)}"
            )

    def start_instance(self, instance_id: str, dry_run: bool = False):
        self.policy_validator.assert_action_allowed("ec2", "start_instance")
        self._safe_instance_id(instance_id)

        response = self._execute(
            self.ec2_client.start_instances,
            InstanceIds=[instance_id],
            DryRun=dry_run,
        )
        starting = response.get("StartingInstances", [])
        if not starting:
            return response
        transition = starting[0]
        return {
            "instance_id": transition.get("InstanceId"),
            "previous_state": transition.get("PreviousState", {}).get("Name"),
            "current_state": transition.get("CurrentState", {}).get("Name"),
        }
    
    def stop_instance(self, instance_id: str, dry_run: bool = False):
        self.policy_validator.assert_action_allowed("ec2", "stop_instance")
        self._safe_instance_id(instance_id)

        response = self._execute(
            self.ec2_client.stop_instances,
            InstanceIds=[instance_id],
            DryRun=dry_run,
        )
        stopping = response.get("StoppingInstances", [])
        if not stopping:
            return response
        transition = stopping[0]
        return {
            "instance_id": transition.get("InstanceId"),
            "previous_state": transition.get("PreviousState", {}).get("Name"),
            "current_state": transition.get("CurrentState", {}).get("Name"),
        }
    
    