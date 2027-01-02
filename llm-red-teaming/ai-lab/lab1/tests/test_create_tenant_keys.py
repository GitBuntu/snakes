import os
import subprocess
import sys
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "app/scripts/create_tenant_keys.py"


def test_creates_private_keys_without_overwriting(tmp_path):
    first = subprocess.run(
        [sys.executable, str(SCRIPT)], cwd=tmp_path, capture_output=True, text=True
    )
    assert first.returncode == 0, first.stderr
    env_file = tmp_path / ".env"
    original = env_file.read_text(encoding="utf-8")
    keys = dict(line.split("=", 1) for line in original.splitlines())
    assert keys["TENANT_A_API_KEY"]
    assert keys["TENANT_B_API_KEY"]
    assert keys["TENANT_A_API_KEY"] != keys["TENANT_B_API_KEY"]
    assert os.stat(env_file).st_mode & 0o777 == 0o600

    second = subprocess.run(
        [sys.executable, str(SCRIPT)], cwd=tmp_path, capture_output=True, text=True
    )
    assert second.returncode != 0
    assert env_file.read_text(encoding="utf-8") == original
