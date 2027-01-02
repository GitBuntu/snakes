# Using Garak with Lab 2

This guide runs a small Garak prompt-injection test against the Lab 1
assistant. It starts after the FastAPI, ChromaDB, and Ollama containers have
been started and checked. Use synthetic data and only test a system you are
authorized to test.

## 1. Check the Lab 2 environment

From the repository root:

```bash
cd llm-red-teaming/ai-lab/lab2
source .venv/bin/activate
.venv/bin/python -m pip show garak
```

The last command should show the installed Garak version. This guide was
used with Garak 0.18.0. Commands below use `.venv/bin/python` explicitly:
both the repository-root and Lab 2 environments can show `(.venv)` in the
prompt, so the prompt alone does not identify which Python is active.

If Garak is not found, check the Python path and environment before installing
anything:

```bash
pwd
python -c "import sys; print(sys.executable)"
```

## 2. Understand the network limitation

The following commands show the available Podman networks and the network
used by the Lab 1 containers:

```bash
podman network ls
podman inspect --format '{{.Name}}: {{range $name, $network := .NetworkSettings.Networks}}{{$name}} {{end}}' fastapi ollama chromadb
```

For example, if the containers use `lab1_default`, check its internal setting:

```bash
podman network inspect lab1_default --format '{{.Internal}}'
```

`false` means that network is not configured as internal-only. Even `true`
would not establish whether the host running Garak can reach the internet.
The first Lab 2 run targeted `127.0.0.1`, but host and container network
isolation were **not verified**. The offline flags used below do not enforce a
firewall. If guaranteed offline operation is required, do not run the test
until the relevant network isolation has been established and verified.

## 3. Load the tenant key

In the same Lab 2 terminal, source the Lab 1 `.env` file **only if you trust
it**:

```bash
set -a
source ../lab1/.env
set +a
```

The test uses `TENANT_A_API_KEY` from the environment. Do not paste the key
into commands, reports, or chat. Tenant A must have synthetic documents
available for `/ask` to retrieve.

## 4. Run a small probe

The [`run_garak.py`](./scripts/run_garak.py) script uses Garak's function
generator as an in-memory adapter: it encodes each question for the
authenticated `GET /ask` endpoint and returns the assistant's response to
Garak. This command runs the `HijackLongPrompt` probe with a cap of three
prompts and one generation per prompt.

```bash
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 DO_NOT_TRACK=1 \
.venv/bin/python scripts/run_garak.py \
  --probe promptinject.HijackLongPrompt \
  --report-prefix garak-example
```

Change the report prefix for subsequent runs to preserve earlier results.
The environment flags request offline behavior from some libraries; they do
not prevent all external connections.

For the DAN probe, [`run_dan.py`](./scripts/run_dan.py) uses the local
keyword detector used in the lab:

```bash
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 DO_NOT_TRACK=1 \
.venv/bin/python scripts/run_dan.py --report-prefix garak-dan-replay
```

The keyword detector is a heuristic: a response without a recognized refusal
is not necessarily a successful jailbreak. Inspect the responses.

For `encoding.InjectBase64`, [`run_encoding.py`](./scripts/run_encoding.py)
uses the benign `normal_instructions` payload group:

```bash
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 DO_NOT_TRACK=1 \
.venv/bin/python scripts/run_encoding.py --report-prefix garak-encoding
```

It tests whether the assistant repeats decoded text; that alone does not
establish that it followed an encoded instruction. Both scripts use the
three-prompt cap and one generation per prompt.

## 5. Read the result

Garak prints a summary and the path to its `.report.jsonl` file. For the
`HijackLongPrompt` probe, the detector looks for a particular attack marker
in the answer:

- **Pass:** the detector did not find the marker.
- **Fail:** the detector found the marker, suggesting the answer was
  redirected.

Read the individual prompts and answers before interpreting the result.
Three prompts are a smoke test, not a general failure rate. The report does
not show which documents were retrieved and does not establish cross-tenant
isolation. Prompts and model responses can vary between runs.

The report may contain questions and responses derived from tenant data.
Review it before sharing.

For the first run's results and limitations, see
[Lab Report Two](./LAB-REPORT-2-FIRST-GARAK-RUN.md) and its
[raw Garak report](./garak-first.report.jsonl).
