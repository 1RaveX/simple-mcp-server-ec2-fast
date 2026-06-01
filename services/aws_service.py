from adapter.ec2 import EC2Adapter
from adapter.mock_ec2 import MockEC2Adapter
from config import AWS_SIMULATE, MOCK_EC2_STATE_FILE


class AWSService:
    def __init__(self, region_name: str):
        if AWS_SIMULATE:
            self.ec2_adapter = MockEC2Adapter(region_name, state_file=MOCK_EC2_STATE_FILE)
        else:
            self.ec2_adapter = EC2Adapter(region_name)

    def get_instance_info(self, instance_id: str):
        return self.ec2_adapter.get_instance_info(instance_id)

    def list_instances(self, filters: list[dict] | None = None, max_results: int = 100):
        return self.ec2_adapter.list_instances(filters=filters, max_results=max_results)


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
    ):
        return self.ec2_adapter.create_instance(
            name=name,
            instance_type=instance_type,
            image_id=image_id,
            key_name=key_name,
            subnet_id=subnet_id,
            security_group_ids=security_group_ids,
            extra_tags=extra_tags,
            dry_run=dry_run,
        )
    
    def start_instance(self, instance_id: str, dry_run: bool = False):
        return self.ec2_adapter.start_instance(instance_id, dry_run=dry_run)

    def stop_instance(self, instance_id: str, dry_run: bool = False):
        return self.ec2_adapter.stop_instance(instance_id, dry_run=dry_run)

    def terminate_instance(self, instance_id: str, dry_run: bool = False):
        return self.ec2_adapter.terminate_instance(instance_id, dry_run=dry_run)
