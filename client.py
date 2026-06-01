# client/test_client.py
from main import create_ec2, list_instances, terminate_ec2

instance_response = create_ec2("web-server")
print(instance_response)
print(list_instances())
terminate_ec2(instance_response["result"]["instance_id"])
print(list_instances())