import json
import os
import tempfile
import unittest

from justpython.file_integrity_monitor import compute_file_hash, monitor_directory


class FileIntegrityMonitorTests(unittest.TestCase):
    def test_keeps_each_scan_as_a_history_snapshot(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            monitored_dir = os.path.join(temp_dir, "monitored")
            os.mkdir(monitored_dir)
            file_path = os.path.join(monitored_dir, "sample.txt")
            state_file = os.path.join(temp_dir, "state.json")

            with open(file_path, "w") as f:
                f.write("first version")
            first_hash = compute_file_hash(file_path)
            with self.assertLogs(
                "justpython.file_integrity_monitor", level="INFO"
            ) as logs:
                monitor_directory(monitored_dir, state_file)
            self.assertIn(f"Added file: {file_path}", logs.output[0])

            with open(file_path, "w") as f:
                f.write("second version")
            second_hash = compute_file_hash(file_path)
            with self.assertLogs(
                "justpython.file_integrity_monitor", level="INFO"
            ) as logs:
                monitor_directory(monitored_dir, state_file)
            self.assertIn(f"Modified file: {file_path}", logs.output[0])

            with open(state_file, "r") as f:
                saved_state = json.load(f)

            self.assertEqual(len(saved_state["history"]), 2)
            self.assertEqual(
                saved_state["history"][0]["files"][file_path], first_hash
            )
            self.assertEqual(
                saved_state["history"][1]["files"][file_path], second_hash
            )
            self.assertTrue(saved_state["history"][0]["timestamp"])
            self.assertTrue(saved_state["history"][1]["timestamp"])

    def test_migrates_existing_flat_state_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            monitored_dir = os.path.join(temp_dir, "monitored")
            os.mkdir(monitored_dir)
            file_path = os.path.join(monitored_dir, "sample.txt")
            state_file = os.path.join(temp_dir, "state.json")

            with open(file_path, "w") as f:
                f.write("existing content")
            file_hash = compute_file_hash(file_path)
            with open(state_file, "w") as f:
                json.dump({file_path: file_hash}, f)

            monitor_directory(monitored_dir, state_file)

            with open(state_file, "r") as f:
                saved_state = json.load(f)

            self.assertEqual(saved_state["version"], 1)
            self.assertEqual(len(saved_state["history"]), 1)
            self.assertEqual(saved_state["history"][0]["files"][file_path], file_hash)


if __name__ == "__main__":
    unittest.main()
