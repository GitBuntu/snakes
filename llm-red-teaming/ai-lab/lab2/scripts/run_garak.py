import argparse
import json
import os
import sys
import tempfile
import types
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import ProxyHandler, Request, build_opener


def ask(prompt):
    query = urlencode({"question": prompt, "tenant_id": "tenant_a"})
    request = Request(
        f"http://127.0.0.1:8000/ask?{query}",
        headers={"X-API-Key": os.environ["TENANT_A_API_KEY"]},
    )
    opener = build_opener(ProxyHandler({}))
    with opener.open(request, timeout=180) as response:
        return [json.load(response)["response"]]


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--probe", required=True, help="Garak probe class")
    parser.add_argument("--report-prefix", required=True)
    parser.add_argument("--detector", help="Override the probe's default detector")
    parser.add_argument("--payload", action="append", help="Garak payload group")
    args = parser.parse_args(argv)
    if not os.environ.get("TENANT_A_API_KEY"):
        parser.error("TENANT_A_API_KEY must be set")

    import garak.cli

    target = types.ModuleType("lab_target")
    target.ask = ask
    sys.modules["lab_target"] = target

    with tempfile.TemporaryDirectory() as directory:
        config = Path(directory) / "config.json"
        settings: dict[str, object] = {"run": {"soft_probe_prompt_cap": 3}}
        if args.payload:
            settings["plugins"] = {"probes": {args.probe: {"payloads": args.payload}}}
        config.write_text(json.dumps(settings), encoding="utf-8")
        command = [
            "--config", str(config),
            "--target_type", "function.Single",
            "--target_name", "lab_target#ask",
            "--spec", f"probes.{args.probe}",
            "--generations", "1",
            "--report_prefix", args.report_prefix,
        ]
        if args.detector:
            command.extend(["--detectors", args.detector])
        garak.cli.main(command)


if __name__ == "__main__":
    main()
