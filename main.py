from typing import Optional

from config import (
    AWS_DEFAULT_AMI,
    AWS_DEFAULT_INSTANCE_TYPE,
    AWS_DEFAULT_KEY_NAME,
    AWS_DEFAULT_SECURITY_GROUP,
    AWS_DEFAULT_SUBNET_ID,
    AWS_REGION,
)
from fastmcp import FastMCP
from services.ai_service import AIService
from services.aws_service import AWSService

mcp = FastMCP("aws-lab")
aws_service = AWSService(region_name=AWS_REGION)
ai_service = AIService()


def _format_ai_response(action: str, payload: dict, result: dict) -> dict:
    assistant_summary = ai_service.summarize_operation(action, payload, result)
    return {
        "action": action,
        "payload": payload,
        "result": result,
        "assistant_summary": assistant_summary,
    }


@mcp.tool
def create_ec2(
    name: str,
    instance_type: str | None = None,
    image_id: Optional[str] = None,
    key_name: Optional[str] = None,
    security_group_ids: Optional[list[str]] = None,
    subnet_id: Optional[str] = None,
):
    instance_type = instance_type or AWS_DEFAULT_INSTANCE_TYPE
    image_id = image_id or AWS_DEFAULT_AMI
    key_name = key_name or (AWS_DEFAULT_KEY_NAME or None)
    subnet_id = subnet_id or (AWS_DEFAULT_SUBNET_ID or None)

    if not security_group_ids and AWS_DEFAULT_SECURITY_GROUP:
        security_group_ids = [AWS_DEFAULT_SECURITY_GROUP]

    if not image_id:
        raise ValueError(
            "Debe definir AWS_DEFAULT_AMI en el entorno o pasar image_id al crear la instancia."
        )

    result = aws_service.create_instance(
        name=name,
        instance_type=instance_type,
        image_id=image_id,
        key_name=key_name,
        security_group_ids=security_group_ids,
        subnet_id=subnet_id,
    )
    return _format_ai_response(
        action="create_ec2",
        payload={
            "name": name,
            "instance_type": instance_type,
            "image_id": image_id,
            "key_name": key_name,
            "security_group_ids": security_group_ids,
            "subnet_id": subnet_id,
        },
        result=result,
    )


@mcp.tool
def list_instances():
    result = aws_service.list_instances()
    return _format_ai_response(
        action="list_instances",
        payload={},
        result={"instances": result},
    )


@mcp.tool
def get_instance_info(instance_id: str):
    result = aws_service.get_instance_info(instance_id)
    return _format_ai_response(
        action="get_instance_info",
        payload={"instance_id": instance_id},
        result={"instance_info": result},
    )


@mcp.tool
def terminate_ec2(instance_id: str):
    result = aws_service.terminate_instance(instance_id)
    return _format_ai_response(
        action="terminate_ec2",
        payload={"instance_id": instance_id},
        result=result,
    )


if __name__ == "__main__":
    mcp.run()
