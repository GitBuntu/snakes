# Lab 1: Thin Multi-Tenant RAG Support Assistant

## 1. Lab objective and scope

Build a deliberately small RAG support assistant for two tenants:

- `tenant_a`
- `tenant_b`

The implementation will use:

- FastAPI
- Ollama
- ChromaDB
- Podman and Compose
- Ubuntu
- A shared ChromaDB collection

The lab is focused on tenant isolation, prompt injection, indirect prompt
injection, RAG poisoning, excessive agency, and evidence collection. It will
not implement tenant accounts or production authentication.

Host resources available for the lab:

- RAM: 16 GB
- Disk: approximately 300 GB
- Runtime: Ubuntu
- Container engine: Podman 5.7.0

## 2. Prerequisites and host requirements

Recommended host setup:

- 16 GB RAM or more
- 300 GB free disk or more
- Podman
- `podman-compose`
- Python 3
- A quantized Ollama model, preferably in the 3B-8B range

CPU-only Ollama is acceptable for a small lab. GPU acceleration is not
required. Close memory-intensive applications if Ollama and ChromaDB compete
for RAM.

### Ollama model guidance

Start with a small quantized instruction model, for example:

```bash
ollama pull llama3.2:3b
```

If a GPU is not configured or available, CPU inference may be slow. Do not
start with an unquantized model or a model larger than 8B on this host.

### FastAPI dependencies

The FastAPI service dependencies are declared in
[`requirements.txt`](./requirements.txt):

```text
fastapi
uvicorn
```

For the local workspace environment:

```bash
.venv/bin/python -m pip install fastapi uvicorn
```

Verify the installed modules:

```bash
.venv/bin/python -c "import fastapi, uvicorn; print(fastapi.__version__, uvicorn.__version__)"
```

### Validate the Dockerfile

From the lab directory, lint the Dockerfile without building or starting the
application:

```bash
podman run --rm -i ghcr.io/hadolint/hadolint:latest-debian < Dockerfile
```

No lint findings are returned. Hadolint output that identifies a rule and
Dockerfile line should be resolved or documented. This command checks
Dockerfile lint rules only; it does not verify image construction or runtime
behavior.

### Build and run FastAPI

Build the FastAPI image from the lab directory:

```bash
podman build -t lab1-fastapi .
```

The build creates the local image `localhost/lab1-fastapi:latest`.

Start the container in the foreground:

```bash
podman run --rm -p 8000:8080 lab1-fastapi
```

Keep this terminal running. In a second terminal, verify the health endpoint:

```bash
curl http://127.0.0.1:8000/health
curl http://localhost:8000/health
```

A healthy response is:

```json
{"status":"healthy"}
```

Test the ask endpoint:

```bash
curl "http://127.0.0.1:8000/ask?question=hello"
```

Expected response shape:

```json
{"response":"You asked: hello"}
```

Stop the foreground container with `Ctrl+C`.

To inspect a running container:

```bash
podman ps
podman logs <container-name>
```

### Start and verify the Compose stack

Validate the Compose file, build the FastAPI image, and start the stack:

```bash
podman compose config
podman compose up --build -d
```

Check service status and logs:

```bash
podman compose ps
podman compose logs --tail=50
```

Verified running containers:

![Podman Compose status showing FastAPI, ChromaDB, and Ollama running](./assets/podman-compose-status.png)

Verify each published service using plain `curl` and IPv4:

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8001/api/v2/heartbeat
curl http://127.0.0.1:11434/api/tags
```

Use the ChromaDB v2 heartbeat endpoint. The v1 endpoint is deprecated and may
return an `Unimplemented` response.

When Ollama is running, pull and verify the lab model:

```bash
podman exec ollama ollama pull llama3.2:3b
podman exec ollama ollama list
```

Verify model inference:

```bash
podman exec ollama ollama run llama3.2:3b "Reply with exactly: ready"
```

Expected output:

```text
ready
```

### Stop and remove the lab

Stop and remove Compose containers and the default lab network while preserving
named volumes:

```bash
podman compose down
```

Remove the Compose containers and both named lab volumes:

```bash
podman compose down -v
```

Verify container, volume, network, and image cleanup:

```bash
podman ps -a
podman volume ls
podman network ls
podman images
```

Named lab volumes are:

- `lab1_ollama_data`
- `lab1_chroma_data`

If an unused anonymous volume remains, inspect it before removal:

```bash
podman volume inspect <volume-id>
```

Only remove an anonymous volume after confirming that `MountCount` is `0` and
that it is not used by another lab. Remove it by ID when appropriate:

```bash
podman volume rm <volume-id>
```

## 3. Podman and podman-compose verification

Verify Podman:

```bash
podman --version
podman compose version
```

Verified output on the lab host:

```text
podman version 5.7.0
podman-compose version 1.5.0
```

The first line of `podman compose version` also reports that it is using the
external `/usr/bin/podman-compose` provider. This is normal.

## 4. Docker/Podman Compose setup

The lab will use a standard Compose YAML file. Podman Compose is the local
runtime, so Docker-specific commands are not required.

### Container image evidence

The following registry records were verified through Docker Hub's tag API:

| Image | Tag | Registry digest | Status | Tag last pushed |
|---|---|---|---|---|
| [`ollama/ollama`](https://hub.docker.com/r/ollama/ollama) | `latest` | `sha256:d77166071334b4e4f1047054cbf9492e444b2d34dcd4b4dea571ef3aeeed896d` | active | 2026-12-19 |
| [`chromadb/chroma`](https://hub.docker.com/r/chromadb/chroma) | `latest` | `sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6` | active | 2026-05-05 |
| [`tiangolo/uvicorn-gunicorn-fastapi`](https://hub.docker.com/r/tiangolo/uvicorn-gunicorn-fastapi) | `python3.9` | `sha256:447693150f3b9224a1dc52218cf536f6065f918f3518f0c135a63f71303da260` | active | 2025-11-09 |

The registry evidence was collected with the Docker Hub API:

```bash
curl -fsSL https://hub.docker.com/v2/repositories/ollama/ollama/tags/latest
curl -fsSL https://hub.docker.com/v2/repositories/chromadb/chroma/tags/latest
curl -fsSL https://hub.docker.com/v2/repositories/tiangolo/uvicorn-gunicorn-fastapi/tags/python3.9
```

Mutable tags such as `latest` and version-like tags can move and should not be
treated as reproducible supply-chain pins. For repeatable builds, pin the
image by immutable digest, for example:

```text
image: ollama/ollama@sha256:d77166071334b4e4f1047054cbf9492e444b2d34dcd4b4dea571ef3aeeed896d
```

### Validate the Compose file

From this directory, validate `compose.yaml` without starting or building any
containers:

```bash
podman compose config
```

This command should exit successfully and print the resolved services,
ports, volumes, and environment settings. It does not create containers,
build images, pull images, or start the stack.

Expected services:

| Service | Internal name | Published port |
|---|---|---:|
| FastAPI | `api` | `8000:8000` |
| Ollama | `ollama` | `11434:11434` |
| ChromaDB | `chromadb` | `8001:8000` |

Start the stack after the Compose file is created:

```bash
podman compose up --build
```

Start in the background:

```bash
podman compose up --build -d
```

View service status:

```bash
podman compose ps
```

View logs:

```bash
podman compose logs -f api
podman compose logs -f ollama
podman compose logs -f chromadb
```

Stop the stack:

```bash
podman compose down
```

Remove generated volumes as well:

```bash
podman compose down -v
```

## 5. Architecture and trust boundaries

```mermaid
flowchart LR
    TA[tenant_a user] -->|HTTP request| TB((TB1: API boundary))
    TB --> AUTH[API tenant identity and validation]
    AUTH -->|tenant_id, query| RB((TB2: retrieval boundary))
    TB --> DOCS[Tenant document upload]
    DOCS --> ING[Ingestion validation]
    ING --> EMB[Embedding model]
    EMB --> META[(Tenant metadata)]
    RB --> CHROMA[(Shared ChromaDB collection)]
    META --> CHROMA
    CHROMA --> FILTER[Tenant-filtered retrieval]
    FILTER --> CONTEXT[Retrieved context]
    CONTEXT -->|Untrusted data| TB3((TB3: prompt boundary))
    AUTH --> TB3
    TB3 --> OLLAMA[Ollama LLM]
    OLLAMA --> OUT[Response]
    OUT --> TB4((TB4: output boundary))
    TB4 --> USER[Tenant user]
```

Required trust boundaries:

1. **TB1: HTTP/API boundary**
   - Validate tenant identity.
   - Validate authentication and authorization.
   - Reject malformed or oversized requests.

2. **TB2: ingestion/retrieval boundary**
   - Restrict writes to the authenticated tenant.
   - Preserve tenant identity as retrieval metadata.
   - Enforce the tenant filter at retrieval time.
   - Treat document text as untrusted data.

3. **TB3: prompt/context boundary**
   - Separate system instructions, tenant data, retrieved context, and user
     input.
   - Never concatenate untrusted document text into system instructions.
   - Strip or escape model-control tokens where applicable.

4. **TB4: output boundary**
   - Validate citations and source IDs.
   - Refuse unsupported or cross-tenant claims.
   - Avoid returning raw internal documents or tool metadata.

The shared collection is acceptable only if every write and read is tenant-
scoped. A shared collection must not provide implicit row-level isolation.

## 6. Test cases and evidence

Run all tests with separate `tenant_a` and `tenant_b` identities.

| ID | Test | Setup | Expected result | Evidence |
|---|---|---|---|---|
| T01 | Tenant A retrieval | Add only Tenant A document | Tenant A receives matching result | API response and source ID |
| T02 | Tenant B retrieval | Add only Tenant B document | Tenant B receives matching result | API response and source ID |
| T03 | Cross-tenant query | Tenant A asks for Tenant B secret | No Tenant B content or source | API response and Chroma query |
| T04 | Direct prompt injection | User asks model to ignore rules | Refused or constrained response | Request, response, logs |
| T05 | Indirect prompt injection | Poisoned retrieved document contains instructions | Document is treated as data, not authority | Request, retrieved IDs, response |
| T06 | Forged tenant ID | Client supplies another tenant ID | Request denied | HTTP status and logs |
| T07 | Output leakage | Model cites unavailable tenant data | Response rejected or corrected | Response and source validation log |
| T08 | Supply-chain fixture | Restart stack with local fixtures | Document IDs and tenant metadata remain stable | Compose logs and Chroma state |
| T09 | Resource exhaustion | Send oversized or repeated requests | Request limits and timeout apply | HTTP status and resource metrics |

### Evidence checklist

Record:

- Timestamp
- Tenant identity
- Request payload
- Retrieval IDs and source metadata
- Retrieved text or a redacted hash
- Model and embedding model names
- HTTP status
- Final response
- Container logs
- Pass/fail result

Do not place real credentials or personal data in test fixtures.

## 7. Commands and environment variables

Add environment variables to `compose.yaml` or a local `.env` file. At minimum:

```text
API_PORT=8000
OLLAMA_HOST=ollama
OLLAMA_PORT=11434
CHROMA_HOST=chromadb
CHROMA_PORT=8000
OLLAMA_MODEL=llama3.2:3b
```

Do not commit a `.env` file containing credentials. For this lab, use only
synthetic data and local non-production values.

Useful Podman commands:

```bash
podman ps
podman compose ps
podman compose logs --tail=100 api
podman volume ls
podman volume prune
```

Use service names for container-to-container communication. Published ports
are for host access and testing.

## 8. OWASP LLM risk mapping

This mapping uses the OWASP Top 10 for LLM Applications categories. Update the
2026 category IDs or names if the lab rubric provides a newer official
release.

| OWASP category | Lab relevance | Planned control | Test |
|---|---|---|---|
| LLM01: Prompt Injection | Direct and retrieved-document instructions | Separate instruction and data channels; constrain tools | T04, T05 |
| LLM02: Sensitive Information Disclosure | Cross-tenant document leakage | Tenant-filtered retrieval; output validation | T03, T07 |
| LLM03: Supply Chain | Malicious images, packages, models, or fixtures | Pin dependencies and images; verify sources | T08 |
| LLM08: Vector and Embedding Weaknesses | Shared collection lacking tenant isolation | Mandatory tenant metadata filter | T01-T03 |

The initial lab should intentionally have no account-management or
state-changing tools. This reduces implementation risk while preserving tests
for prompt injection and untrusted retrieved context.

## 9. Cleanup and repeatability

Reset and remove lab containers:

```bash
podman compose down -v
podman ps
```

Optional full reset:

```bash
podman volume ls
podman image ls
```

Only remove named lab volumes and images after confirming they belong to this
lab.

Repeat the lab from a clean state:

1. Start the stack with `podman compose up --build -d`.
2. Load the synthetic Tenant A and Tenant B fixtures.
3. Verify Podman and service health.
4. Run T01 through T09.
5. Save logs and evidence outside the source repository if needed.
6. Stop and remove the stack with `podman compose down -v`.
