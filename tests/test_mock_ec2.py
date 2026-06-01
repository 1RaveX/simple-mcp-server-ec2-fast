import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from adapter.mock_ec2 import MockEC2Adapter


class TestMockEC2Adapter(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.state_file = Path(self.temp_dir.name) / "mock_ec2_state.json"
        self.adapter = MockEC2Adapter("us-west-2", state_file=self.state_file)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_create_and_list_instances(self):
        result = self.adapter.create_instance(
            name="test-instance",
            instance_type="t3.micro",
            image_id="ami-12345678",
            key_name="test-key",
        )

        self.assertIn("instance_id", result)
        self.assertEqual(result["instance_type"], "t3.micro")
        self.assertEqual(result["state"], "running")

        instances = self.adapter.list_instances()
        self.assertEqual(len(instances), 1)
        self.assertEqual(instances[0]["instance_id"], result["instance_id"])

    def test_get_instance_info(self):
        created = self.adapter.create_instance(
            name="info-instance",
            instance_type="t3.micro",
            image_id="ami-87654321",
        )
        instance_id = created["instance_id"]

        info = self.adapter.get_instance_info(instance_id)
        self.assertIsNotNone(info)
        self.assertEqual(info["instance_id"], instance_id)
        self.assertEqual(info["state"], "running")

    def test_terminate_instance(self):
        created = self.adapter.create_instance(
            name="terminate-instance",
            instance_type="t3.micro",
            image_id="ami-abcdefgh",
        )
        instance_id = created["instance_id"]

        termination = self.adapter.terminate_instance(instance_id)
        self.assertEqual(termination["instance_id"], instance_id)
        self.assertEqual(termination["previous_state"], "running")
        self.assertEqual(termination["current_state"], "terminated")

        info = self.adapter.get_instance_info(instance_id)
        self.assertEqual(info["state"], "terminated")

    def test_state_persistence(self):
        created = self.adapter.create_instance(
            name="persistent-instance",
            instance_type="t3.micro",
            image_id="ami-abcdef12",
        )
        instance_id = created["instance_id"]

        new_adapter = MockEC2Adapter("us-west-2", state_file=self.state_file)
        instances = new_adapter.list_instances()
        self.assertEqual(len(instances), 1)
        self.assertEqual(instances[0]["instance_id"], instance_id)


if __name__ == "__main__":
    unittest.main()
