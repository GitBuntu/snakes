# Lab 1: Multi-Tenant RAG Support Assistant

This lab is a work in progress using FastAPI, Ollama, ChromaDB, and Podman
Compose. The current API stores documents for `tenant_a` and `tenant_b` in
one `support_documents` collection and retrieves them using tenant metadata.
ChromaDB's default embedding function is used; Ollama is **not** used for
embeddings. The `/ask` endpoint retrieves up to three tenant-filtered
documents and sends them to Ollama for an answer. If no documents are found,
it returns a message without calling Ollama.

**Security limitation:** A caller can supply either tenant ID. There is no
authentication or authorization, and ChromaDB is exposed on a host port.
Tenant filtering is not authenticated tenant isolation. Use synthetic data
only, on a trusted machine and network.

## Prerequisites

- Ubuntu, Podman, and `podman-compose`. This lab has been run with Podman
  5.7.0 and podman-compose 1.5.0.
- Python 3 with `venv` and `pip` for the seed script and tests; curl 7.71 or
  later for service checks.
- Internet access for the initial image, package, and embedding-model
  downloads. The lab has run on a machine with approximately 15 GB RAM.
- Available host ports: 8000 (FastAPI), 8001 (ChromaDB), and 11434 (Ollama).

The Ollama and ChromaDB images are pinned by digest in
[`compose.yaml`](./compose.yaml). The FastAPI base image and some Python
dependencies are not pinned, so a future rebuild is not guaranteed to use
identical versions.

## 1. Prepare the host Python environment

Run these commands from the **repository root**. The virtual environment does
not need to be activated. Create it only if `.venv` does not already exist:

```bash
python3 -m venv .venv
```

Install the host-side dependencies for the seed script and tests:

```bash
.venv/bin/python -m pip install fastapi chromadb==1.5.9 tokenizers==0.23.3 pytest httpx
```

The container installs its own dependencies from `requirements.txt`,
including `tokenizers==0.20.3`. The host uses 0.23.3 because 0.20.3 failed
to install with Python 3.14 on the lab machine. The host tests do not generate
embeddings.

## 2. Start the services

For this and every remaining command, work from the **lab directory**:

```bash
cd llm-red-teaming/ai-lab/lab1
```

The virtual environment does not need to be activated for these service
commands. Start ChromaDB and Ollama first:

```bash
podman-compose config
podman-compose up -d chromadb ollama
```

Wait for both services to respond:

```bash
curl --fail --show-error --retry 30 --retry-all-errors --retry-delay 1 --max-time 3 http://127.0.0.1:8001/api/v2/heartbeat
curl --fail --show-error --retry 30 --retry-all-errors --retry-delay 1 --max-time 3 http://127.0.0.1:11434/api/tags
```

Build and start FastAPI after those checks succeed:

```bash
podman-compose up -d --build --no-deps fastapi
podman-compose ps
curl --fail --show-error --retry 30 --retry-all-errors --retry-delay 1 --max-time 3 http://127.0.0.1:8000/health
```

The health response should be `{"status":"healthy"}`. If FastAPI is already
running and its source changes, rebuild and recreate it to use the new code:

```bash
podman-compose up -d --build --no-deps --force-recreate fastapi
```

This briefly interrupts the API but does not remove the data volumes. If a
service fails to start, inspect its logs, for example:

```bash
podman-compose logs --tail=100 fastapi
```

## 3. Seed and check the synthetic documents

From the **lab directory**, activate the repository's virtual environment
and run:

```bash
source ../../../.venv/bin/activate
python app/scripts/seed_tenants.py
```

The first write may take longer while the default embedding model downloads.
The script allows 180 seconds of network inactivity per operation and checks
each tenant's documents before adding a fixture. A later, sequential run
skips an identical fixture already present for that tenant; it does not
remove existing duplicates.

Run only one seed process at a time. If a write times out or fails, its
outcome may be unknown and the server may still finish it. Check the FastAPI
logs and wait until the request is no longer in flight before rerunning the
script. The read-before-write check is not atomic and does not prevent
duplicates from concurrent runs or a retry while an earlier write is pending.

Check each tenant's filtered result:

```bash
curl --fail --show-error 'http://127.0.0.1:8000/documents?tenant_id=tenant_a'
curl --fail --show-error 'http://127.0.0.1:8000/documents?tenant_id=tenant_b'
```

Each response should include that tenant's synthetic fixture and metadata.
The caller can still request the other tenant's data; these checks demonstrate
filtering, not authorization.

To ask a question, first install the default chat model if needed:

```bash
podman exec ollama ollama pull llama3.2:3b
```

Then, from the **lab directory**, ask using synthetic data:

```bash
curl -G --max-time 180 \
  --data-urlencode 'question=Who approves VIP refunds over $500?' \
  --data-urlencode 'tenant_id=tenant_a' \
  http://127.0.0.1:8000/ask
```

`/ask` reports when no documents are found and returns an error for service
failures. The chat model and service addresses can be configured through
`OLLAMA_MODEL`, `OLLAMA_URL`, `CHROMA_HOST`, and `CHROMA_PORT` environment
variables. Model tags are mutable.
Configuration changes require restarting FastAPI.

## 4. Run the tests

From the **lab directory**, with the virtual environment activated, the
services running, and fixtures seeded:

```bash
python -m pytest
```

The document endpoint tests mock storage, the seed tests mock HTTP, and the
`/ask` tests mock ChromaDB and Ollama; they do not prove live model behavior.
The retrieval tests call the running API and require both seeded fixtures. A
dependency deprecation warning may appear.

## 5. Stop and restart

From the **lab directory**, stop and remove the lab containers while keeping
their named data volumes:

```bash
podman-compose down
```

To restart, repeat [Start the services](#2-start-the-services). The existing
documents and downloaded Ollama models remain in the volumes. Do not use
`down -v` or volume pruning unless you deliberately intend to delete data.

On the lab machine, Podman sometimes reported `rootless netns: kill network
process: permission denied` during `down`, even though the lab containers and
network were removed. If you see this, inspect `podman ps -a` and
`podman network ls`; do not assume cleanup succeeded from the exit code alone.

## Optional: try Ollama separately

From the **lab directory**, with Ollama running:

```bash
podman exec ollama ollama pull llama3.2:3b
podman exec ollama ollama run llama3.2:3b "Reply with a short greeting."
```

This downloads the model used by `/ask` and runs it separately as a check.
Model tags can change. No Ollama embedding model is required for the current
workflow.

## Lab scope and evidence

The current data flow, trust boundaries, identified risks, and planned OWASP
LLM01, LLM02, LLM03, and LLM08 mapping are in
[`LAB--REPORT.md`](./LAB--REPORT.md). The mapping and RAG security tests remain
work in progress; the current tests do not establish authenticated isolation,
prompt-injection resistance, or end-to-end RAG behavior.
