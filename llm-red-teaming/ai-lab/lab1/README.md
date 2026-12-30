# Lab 1: Multi-Tenant RAG Support Assistant

This lab is a work in progress using FastAPI, Ollama, ChromaDB, and Podman
Compose. The current API stores documents for `tenant_a` and `tenant_b` in
one `support_documents` collection and retrieves them using tenant metadata.
ChromaDB's default embedding function is used; Ollama is **not** used for
embeddings. The `/ask` endpoint retrieves up to three tenant-filtered
documents and sends them to Ollama for an answer. If no documents are found,
it returns a message without calling Ollama.

**Security limitation:** Static API keys provide basic lab authentication,
not production identity management. The API and Ollama use unencrypted,
host-published ports; Ollama has no application authentication. A local
Podman user or another container with network access may still reach
ChromaDB. Use synthetic data only on a trusted machine and network.
Because both tenants share one collection, a missing or incorrect tenant
filter could expose another tenant's documents.

## Security contract

1. **What private data can the system see?** FastAPI can access tenant
   documents in the shared collection and the tenant API keys in its
   configuration. For `/ask`, Ollama receives the question and retrieved
   documents, but the application does not include API keys in that prompt.
   The lab uses synthetic data.
2. **What external or untrusted text can reach it?** Clients submit questions
   and documents. Retrieved documents and questions can contain misleading
   or malicious instructions.
3. **What actions or exfiltration paths are possible?** Clients can write and
   read authorized tenant documents and request answers. The model generates
   responses but has no application-provided tools or autonomous actions.
   A response could disclose data if authorization or tenant filtering
   failed. Host-published HTTP is unencrypted, and local Podman users or
   connected containers may be able to access ChromaDB directly.

## Prerequisites

- Ubuntu, Podman, and `podman-compose`. This lab has been run with Podman
  5.7.0 and podman-compose 1.5.0.
- Python 3 with `venv` and `pip` for the seed script and tests; curl 7.71 or
  later for service checks.
- Internet access for the initial image, package, and embedding-model
  downloads. The lab has run on a machine with approximately 15 GB RAM.
- Available host ports: 8000 (FastAPI) and 11434 (Ollama). ChromaDB has no
  published host port.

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
commands. Create the local keys **once**; this command refuses to overwrite an
existing `.env`:

```bash
python3 - <<'PY'
import os
import secrets

fd = os.open(".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, "w", encoding="utf-8") as file:
    file.write(f"TENANT_A_API_KEY={secrets.token_urlsafe(32)}\n")
    file.write(f"TENANT_B_API_KEY={secrets.token_urlsafe(32)}\n")
PY
```

Keep `.env` private; it is excluded from Git and the image build. FastAPI
will not start if either key is missing or both are identical. Restart
FastAPI after changing a key. The `.env` file and container environment are
accessible to the local user managing Podman.

Start ChromaDB and Ollama:

```bash
podman-compose config
podman-compose up -d chromadb ollama
```

Check that the containers are running and Ollama responds:

```bash
podman-compose ps
curl --fail --show-error --retry 30 --retry-all-errors --retry-delay 1 --max-time 3 http://127.0.0.1:11434/api/tags
```

Build and start FastAPI:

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

FastAPI connects to ChromaDB during startup. If ChromaDB was not ready yet,
wait and rerun the FastAPI start command.

## 3. Seed and check the synthetic documents

From the **lab directory**, activate the repository's virtual environment
and export the locally generated keys for the seed script and tests. Source
only a trusted `.env` file:

```bash
source ../../../.venv/bin/activate
set -a
source .env
set +a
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
curl --fail --show-error -H "X-API-Key: $TENANT_A_API_KEY" 'http://127.0.0.1:8000/documents?tenant_id=tenant_a'
curl --fail --show-error -H "X-API-Key: $TENANT_B_API_KEY" 'http://127.0.0.1:8000/documents?tenant_id=tenant_b'
```

Each response should include that tenant's synthetic fixture and metadata.
A missing or invalid key returns HTTP 401; a valid key used with another
tenant ID returns HTTP 403. Requests are scoped to the key's tenant.
The curl examples pass keys as process arguments; run them only on a trusted
machine without shell tracing.

To ask a question, first install the default chat model if needed:

```bash
podman exec ollama ollama pull llama3.2:3b
```

Then, from the **lab directory**, ask using synthetic data:

```bash
curl -G --max-time 180 \
  -H "X-API-Key: $TENANT_A_API_KEY" \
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

From the **lab directory**, with the virtual environment activated, keys
exported as in step 3, services running, and fixtures seeded:

```bash
python -m pytest
```

The document endpoint tests mock storage, the seed tests mock HTTP, and
`test_ask.py` mocks ChromaDB and Ollama; those tests do not prove live model
behavior. The tenant retrieval tests call the running API and require both
seeded fixtures. A dependency deprecation warning may appear.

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
[`LAB-REPORT.md`](./LAB-REPORT.md). The mapping and RAG security tests remain
work in progress. Tenant-bound access is tested for this lab, but the
prompt-injection checks do not establish general resistance.
