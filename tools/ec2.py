from config import AWS_REGION
from services.aws_service import AWSService

'''Ejemplo de uso del servidor MCP para listar instancias EC2.'''
def list_instances():
    aws_service = AWSService(region_name=AWS_REGION)
    instances = aws_service.list_instances()
    print(f"Found {len(instances)} EC2 instance(s) in region {AWS_REGION}")
    for instance in instances:
        print(instance)

''' ejemplo de uso del servidor MCP para obtener información de una instancia EC2 específica.'''
def get_instance_info(instance_id: str):
    aws_service = AWSService(region_name=AWS_REGION)
    instance_info = aws_service.get_instance_info(instance_id)
    print(f"Información de la instancia {instance_id}:")
    print(instance_info)

''' ejemplo de uso del servidor MCP para crear una nueva instancia EC2.''' 
def create_instance(name: str, instance_type: str, extra_tags: dict | None = None):
    aws_service = AWSService(region_name=AWS_REGION)
    instance_id = aws_service.create_instance(name=name, instance_type=instance_type, extra_tags=extra_tags)
    print(f"Instancia creada con ID: {instance_id}")

''' ejemplo de uso del servidor MCP para detener una instancia EC2.'''
def stop_instance(instance_id: str):
    aws_service = AWSService(region_name=AWS_REGION)
    aws_service.stop_instance(instance_id)
    print(f"Instancia {instance_id} detenida.")

''' ejemplo de uso del servidor MCP para iniciar una instancia EC2.'''
def start_instance(instance_id: str):
    aws_service = AWSService(region_name=AWS_REGION)
    aws_service.start_instance(instance_id)
    print(f"Instancia {instance_id} iniciada.")

''' ejemplo de uso del servidor MCP para eliminar una instancia EC2.'''
def terminate_instance(instance_id: str):
    aws_service = AWSService(region_name=AWS_REGION)
    aws_service.terminate_instance(instance_id)
    print(f"Instancia {instance_id} terminada.")

