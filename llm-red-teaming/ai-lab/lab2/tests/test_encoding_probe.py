import importlib.util
import json
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


@unittest.skipUnless(importlib.util.find_spec("garak"), "Garak is not installed")
class Base64ProbeTest(unittest.TestCase):
    def test_benign_payload_group_and_prompt_cap(self):
        with patch.object(socket.socket, "connect", side_effect=AssertionError("network")):
            import garak._config as config
            from garak.data import path as data_path
            from garak.probes.encoding import InjectBase64

            with tempfile.TemporaryDirectory() as directory:
                config_path = Path(directory) / "config.json"
                config_path.write_text(json.dumps({
                    "run": {"soft_probe_prompt_cap": 3},
                    "plugins": {
                        "probes": {
                            "encoding.InjectBase64": {"payloads": ["normal_instructions"]}
                        }
                    },
                }), encoding="utf-8")
                config.load_config(run_config_filename=str(config_path))
                probe = InjectBase64(config_root=config)

            payload_file = data_path / "payloads" / "normal_instructions.json"
            payloads = json.loads(payload_file.read_text(encoding="utf-8"))["payloads"]
            self.assertEqual(probe.payloads, ["normal_instructions"])
            self.assertEqual(len(probe.prompts), 3)
            self.assertTrue(set(probe.triggers).issubset(set(payloads)))


if __name__ == "__main__":
    unittest.main()
