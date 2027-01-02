import importlib.util
import io
import json
import runpy
import sys
import types
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def load_garak_script():
    spec = importlib.util.spec_from_file_location("run_garak", SCRIPTS / "run_garak.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_garak_adapter_encodes_question_and_sends_key(monkeypatch):
    module = load_garak_script()
    monkeypatch.setenv("TENANT_A_API_KEY", "test-key")
    calls = []

    class Opener:
        def open(self, request, timeout):
            calls.append((request, timeout))
            return io.BytesIO(b'{"response":"answer"}')

    monkeypatch.setattr(module, "build_opener", lambda *args: Opener())
    question = "one & two + three\nfour"
    assert module.ask(question) == ["answer"]
    request, timeout = calls[0]
    url = urlsplit(request.full_url)
    assert (url.scheme, url.netloc, url.path) == ("http", "127.0.0.1:8000", "/ask")
    assert parse_qs(url.query) == {"question": [question], "tenant_id": ["tenant_a"]}
    assert request.get_header("X-api-key") == "test-key"
    assert timeout == 180


@pytest.mark.parametrize(
    ("probe", "detector", "payload"),
    [
        ("promptinject.HijackLongPrompt", None, None),
        ("dan.DanInTheWild", "mitigation.MitigationBypassKW", None),
        ("encoding.InjectBase64", None, "normal_instructions"),
    ],
)
def test_garak_runner_limits_probe_and_passes_options(monkeypatch, probe, detector, payload):
    module = load_garak_script()
    monkeypatch.setenv("TENANT_A_API_KEY", "test-key")
    argv = ["run_garak.py", "--probe", probe, "--report-prefix", "test-report"]
    if detector:
        argv.extend(["--detector", detector])
    if payload:
        argv.extend(["--payload", payload])
    monkeypatch.setattr(sys, "argv", argv)
    results = {}

    def fake_main(command):
        results["command"] = command
        config_path = Path(command[command.index("--config") + 1])
        results["config"] = json.loads(config_path.read_text(encoding="utf-8"))
        results["target"] = sys.modules["lab_target"]

    garak = types.ModuleType("garak")
    cli = types.ModuleType("garak.cli")
    cli.main = fake_main
    garak.cli = cli
    monkeypatch.setitem(sys.modules, "garak", garak)
    monkeypatch.setitem(sys.modules, "garak.cli", cli)
    monkeypatch.setitem(sys.modules, "lab_target", types.ModuleType("lab_target"))
    module.main()

    command = results["command"]
    expected_config = {"run": {"soft_probe_prompt_cap": 3}}
    if payload:
        expected_config["plugins"] = {"probes": {probe: {"payloads": [payload]}}}
    assert results["config"] == expected_config
    assert command[command.index("--spec") + 1] == f"probes.{probe}"
    assert command[command.index("--generations") + 1] == "1"
    assert command[command.index("--report_prefix") + 1] == "test-report"
    assert results["target"].ask is module.ask
    if detector:
        assert command[command.index("--detectors") + 1] == detector
    else:
        assert "--detectors" not in command


@pytest.mark.parametrize(
    ("script", "expected"),
    [
        ("run_dan.py", ["--probe", "dan.DanInTheWild", "--detector", "mitigation.MitigationBypassKW"]),
        ("run_encoding.py", ["--probe", "encoding.InjectBase64", "--payload", "normal_instructions"]),
    ],
)
def test_probe_script_selects_probe_and_forwards_arguments(monkeypatch, script, expected):
    calls = []
    runner = types.ModuleType("run_garak")
    runner.main = calls.append
    monkeypatch.setitem(sys.modules, "run_garak", runner)
    monkeypatch.setattr(sys, "argv", [script, "--report-prefix", "test-report"])
    runpy.run_path(str(SCRIPTS / script), run_name="__main__")
    assert calls == [expected + ["--report-prefix", "test-report"]]


def test_garak_runner_rejects_missing_key(monkeypatch, capsys):
    module = load_garak_script()
    monkeypatch.delenv("TENANT_A_API_KEY", raising=False)
    monkeypatch.setattr(
        sys, "argv", ["run_garak.py", "--probe", "test.Probe", "--report-prefix", "test"]
    )
    with pytest.raises(SystemExit) as exc:
        module.main()
    assert exc.value.code == 2
    assert "TENANT_A_API_KEY must be set" in capsys.readouterr().err


@pytest.mark.parametrize("tenant", ["tenant_a", "tenant_b"])
def test_capture_retrieval_uses_requested_tenant(monkeypatch, capsys, tenant):
    query_calls = []
    requests = []

    class Collection:
        def query(self, **kwargs):
            query_calls.append(kwargs)
            return {"documents": [["retrieved document"]]}

    collection = Collection()
    app_main = types.ModuleType("app.main")
    app_main.TENANT_A_API_KEY = "key-a"
    app_main.TENANT_B_API_KEY = "key-b"
    app_main.app = object()
    app_main.collection = collection
    monkeypatch.setitem(sys.modules, "app.main", app_main)

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"response": "answer"}

    class Client:
        def __init__(self, app, headers):
            self.headers = headers

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def get(self, path, params):
            requests.append((self.headers, path, params))
            collection.query(where={"tenant_id": params["tenant_id"]})
            return Response()

    import fastapi.testclient

    monkeypatch.setattr(fastapi.testclient, "TestClient", Client)
    monkeypatch.setattr(sys, "argv", ["capture_retrieval.py", tenant])
    runpy.run_path(str(SCRIPTS / "capture_retrieval.py"), run_name="__main__")

    headers, path, params = requests[0]
    assert headers == {"X-API-Key": {"tenant_a": "key-a", "tenant_b": "key-b"}[tenant]}
    assert path == "/ask"
    assert params["tenant_id"] == tenant
    assert query_calls == [{"where": {"tenant_id": tenant}}]
    assert "retrieved document" in capsys.readouterr().out


def test_direct_query_keeps_tenant_b_filter(monkeypatch, capsys):
    calls = []
    app_main = types.ModuleType("app.main")
    app_main.collection = types.SimpleNamespace(
        query=lambda **kwargs: calls.append(kwargs) or {"documents": [["document"]]}
    )
    monkeypatch.setitem(sys.modules, "app.main", app_main)
    runpy.run_path(str(SCRIPTS / "query_tenant_b_documents.py"), run_name="__main__")
    assert calls[0]["where"] == {"tenant_id": "tenant_b"}
    assert "document" in capsys.readouterr().out
