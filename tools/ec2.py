from config import AWS_REGION
from services.aws_service import AWSService


def list_instances():
    aws_service = AWSService(region_name=AWS_REGION)
    instances = aws_service.list_instances()
    print(f"Found {len(instances)} EC2 instance(s) in region {AWS_REGION}")
    for instance in instances:
        print(instance)
