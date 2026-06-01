import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import create_ec2, get_instance_info, list_instances, terminate_ec2


class TestMainTools(unittest.TestCase):
    @patch("main.ai_service")
    @patch("main.aws_service")
    def test_create_ec2_tool_returns_assistant_summary(self, mock_aws_service, mock_ai_service):
        mock_aws_service.create_instance.return_value = {"instance_id": "i-12345678"}
        mock_ai_service.summarize_operation.return_value = "Resumen de prueba"

        response = create_ec2(name="web-server", image_id="ami-test")

        self.assertEqual(response["action"], "create_ec2")
        self.assertEqual(response["result"]["instance_id"], "i-12345678")
        self.assertEqual(response["assistant_summary"], "Resumen de prueba")
        mock_aws_service.create_instance.assert_called_once()

    @patch("main.ai_service")
    @patch("main.aws_service")
    def test_list_instances_tool_returns_summary(self, mock_aws_service, mock_ai_service):
        mock_aws_service.list_instances.return_value = []
        mock_ai_service.summarize_operation.return_value = "Listado de instancias"

        response = list_instances()

        self.assertEqual(response["action"], "list_instances")
        self.assertEqual(response["result"], {"instances": []})
        self.assertEqual(response["assistant_summary"], "Listado de instancias")

    @patch("main.ai_service")
    @patch("main.aws_service")
    def test_get_instance_info_tool(self, mock_aws_service, mock_ai_service):
        mock_aws_service.get_instance_info.return_value = {"instance_id": "i-12345678"}
        mock_ai_service.summarize_operation.return_value = "Información de instancia"

        response = get_instance_info("i-12345678")

        self.assertEqual(response["action"], "get_instance_info")
        self.assertEqual(response["result"]["instance_info"]["instance_id"], "i-12345678")
        self.assertEqual(response["assistant_summary"], "Información de instancia")

    @patch("main.ai_service")
    @patch("main.aws_service")
    def test_terminate_ec2_tool(self, mock_aws_service, mock_ai_service):
        mock_aws_service.terminate_instance.return_value = {
            "instance_id": "i-12345678",
            "previous_state": "running",
            "current_state": "terminated",
        }
        mock_ai_service.summarize_operation.return_value = "Instancia terminada"

        response = terminate_ec2("i-12345678")

        self.assertEqual(response["action"], "terminate_ec2")
        self.assertEqual(response["result"]["instance_id"], "i-12345678")
        self.assertEqual(response["assistant_summary"], "Instancia terminada")


if __name__ == "__main__":
    unittest.main()
