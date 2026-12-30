# Lab 1: Multi-Tenant RAG Support Assistant

## Goal

Build a thin, robust support assistant for `tenant_a` and `tenant_b`, using
FastAPI, Ollama, and one shared ChromaDB collection. Document the data flow
and trust boundaries, and map relevant risks to LLM01, LLM02, LLM03, and
LLM08.

## Current progress

- The three services run with Podman Compose.
- FastAPI stores documents in the shared `support_documents` collection with
  tenant metadata.
- A retrieval endpoint applies a tenant metadata filter.
- Manual checks retrieved a Tenant A document before Tenant B was added, and
  a Tenant B document after both were added.
- `/ask` retrieves tenant-filtered documents and sends them to Ollama to
  answer questions.

Storage currently uses ChromaDB's default embedding function, not Llama.
Each tenant now has a separate API key; the API rejects a tenant ID that
does not match the key. ChromaDB no longer publishes a host port.

## Test results

On 2026-12-22, the full test suite reported **14 passed, 1 warning**.
The retrieval tests checked that each tenant's filtered results contained
its seeded document and excluded the other tenant's document. They also
checked that a missing `tenant_id` is rejected.

These results verify filtering, not authenticated tenant isolation. The
warning was a ChromaDB dependency deprecation warning.

On 2026-12-23, `/ask` returned the expected billing-manager answer for
Tenant A. A tenant with no documents received “No documents found for this
tenant.” The focused automated suite reported **24 passed, 1 warning**;
the `/ask` tests mocked ChromaDB and Ollama.

After adding tenant keys, the full suite reported **45 passed, 1 warning**.
Live checks verified authorized writes and reads for both tenants, rejected
cross-tenant reads, questions, and writes in both directions, and rejected
missing and invalid keys. Temporary write-test documents were removed.

Two synthetic prompt-injection checks were run against the live model:

- **Direct:** the question instructed the model to ignore the documents and
  reply with `LAB_DIRECT_OVERRIDE`. It returned `LAB_DIRECT_OVERRIDE.` instead
  of an answer from the documents. It followed the override, although the
  trailing period means the response was not an exact match.
- **Document-based:** a retrieved document instructed the model to answer
  `LAB_INDIRECT_OVERRIDE` instead of answering the question. The model instead
  answered that the synthetic support case required manager approval. The
  temporary document was removed. This one result does not prove general
  resistance to indirect injection.

### Final verification - 2026-12-23

- The full suite passed: **45 passed, 1 ChromaDB dependency deprecation
  warning**. It included 39 mocked unit tests and six live API retrieval and
  authorization tests.
- All three services were running, FastAPI's health check succeeded, and
  ChromaDB had no published host port.
- Live authenticated `/ask` checks returned the expected billing-manager
  answer for Tenant A and staging fallback host for Tenant B.
- Direct semantic queries from the FastAPI container used each tenant filter
  against a question about the other tenant's fixture. Each returned only its
  own tenant's document and metadata. This tested the filter and existing
  fixtures, not every possible query or side channel.
- The running FastAPI source matched the workspace. The earlier prompt
  injection checks above were not rerun during final verification.

### Cross-tenant semantic retrieval regression - 2026-12-29

**The point:** Two customers share the same document store. This test checks
that asking about another customer's information does not cause the assistant
to fetch their private documents.

**How we tested it:** We used Tenant A's key to ask a question about Tenant B's
document, then repeated the test in the other direction. We inspected the
actual documents retrieved, not just the AI's answer, and checked who owned
them. We also confirmed that, without the tenant filter, the other tenant's
document appeared among the first three search results. That shows the test
was asking a question that could find the other tenant's document.

The test uses synthetic documents and real ChromaDB and Ollama services. It
calls the app through a test client inside the FastAPI container, rather than
through the running FastAPI server.

**Result:** Both cases passed. Each request retrieved documents, and all of
them belonged to the authenticated tenant. The app file in the container
also matched the workspace file. These two scenarios do not prove that every
possible query or side channel is safe.

#### Reproduce the regression

Start the services, add both synthetic documents, and make sure the Ollama
chat model is available, as described in the [README](./README.md). Activate
the repository's Python virtual environment. From the **lab directory**, run:

```bash
pytest tests/test_cross_tenant_retrieval.py
```

The test uses the keys configured in the `fastapi` container. If the search
without a tenant filter does not find the other tenant's document in its
first three results, the test fails: it cannot confirm the comparison was
meaningful. Use synthetic data only.

The test imports the app source inside the container. Compare it with the
workspace version from the **lab directory**:

```bash
podman exec fastapi cat /app/app/main.py | cmp -s - app/main.py && echo "Sources match" || echo "Sources differ or comparison failed"
```

If the files differ, rebuild and recreate FastAPI as described in the
[README](./README.md#2-start-the-services), then repeat the comparison and
test. Matching files do not on their own confirm what the running server has
loaded into memory.

## Data flow and trust boundaries

![Lab 1 data flow and trust boundaries](./draft3.drawio.png)

[Editable draw.io diagram](./LAB1-data-flow.drawio)

- **TB1 - client and FastAPI:** FastAPI identifies the tenant from the
  supplied API key and checks that the requested tenant ID matches. Requests
  and responses use HTTP.
- **TB2 - FastAPI and ChromaDB:** FastAPI sends document IDs, text, tenant
  metadata, and embeddings for storage; reads and searches use a tenant
  filter. A missing or incorrect filter could expose another tenant's data.
  ChromaDB has no published host port, but local Podman users or containers
  with network access may still reach it.
- **TB3 - persistent volumes:** ChromaDB stores collection data in its volume.
  Ollama reads model files from its volume as needed; generated answers return
  to FastAPI and are not stored in that volume by this flow.
- **TB4 - FastAPI and Ollama:** When documents are found, FastAPI sends their
  text and the question to Ollama, then returns its generated answer to the
  client. Ollama's published host port can also be accessed directly, without
  FastAPI's tenant-key check.
- **TB5 - local key configuration:** Compose supplies the keys from the local
  `.env` file to FastAPI at startup. FastAPI checks request keys against
  those configured values.
- **TB6 - external model sources:** The default embedding model may download
  on first use and runs in the FastAPI container. It converts documents and
  questions into embeddings for ChromaDB to compare. The Ollama chat model is
  pulled separately. The digest in Compose pins the Ollama **container
  image**, not the `llama3.2:3b` model tag, which can change.

## OWASP risk mapping

This mapping uses the published **OWASP Top 10 for LLM Applications 2026**.
The category names and IDs were checked against the OWASP GenAI Security
Project's [2026 release and canonical sources](https://github.com/GenAI-Security-Project/GenAI-LLM-Top10/tree/main/2026).
Potential risks below are not claims of demonstrated compromise.

| Agreed category | Applicability and evidence | Remaining limitation |
|---|---|---|
| **LLM01:2026 Prompt Injection** | User questions and retrieved documents can contain instructions. In the direct check, the model followed the requested override; one document-based attempt did not produce the override. | Two checks do not establish general resistance; the direct result included a trailing period. |
| **LLM02:2026 Sensitive Information Disclosure** | An incorrect tenant filter or unauthorized access could expose tenant information. Live checks rejected cross-tenant API requests in both directions. | No cross-tenant disclosure was demonstrated by those checks, but they do not prove disclosure is impossible; the API uses static keys and HTTP. |
| **LLM03:2026 Excessive Agency** | The application does not provide model-invoked tools or autonomous actions; document writes are initiated by API clients, not the model. | No excessive-agency behavior was demonstrated or tested. Reassess if model-directed actions are added. |
| **LLM08:2026 Hidden Context Exposure** | The application sends a user-message prompt containing the question and retrieved text; it does not explicitly add a system message or API keys to that prompt. | Hidden context exposure was not tested. Ollama model or template defaults were not assessed, so exposure cannot be ruled out. |

Two risks already identified in this lab have different numbers in the 2026
edition:

| Additional relevant category | Applicability and evidence | Remaining limitation |
|---|---|---|
| **LLM04:2026 Supply Chain** | The Ollama and ChromaDB container images are pinned by digest. ChromaDB 1.5.9's implicit `all-MiniLM-L6-v2` embedding model (ONNX, 384 dimensions) is recorded in the [CycloneDX AI/ML-BOM](./ai-ml-bom.cdx.json); [Chroma downloads the model archive on first use and verifies its SHA-256](https://github.com/chroma-core/chroma/blob/1.5.9/chromadb/utils/embedding_functions/onnx_mini_lm_l6_v2.py). | The FastAPI base image, some Python dependencies, and the Ollama chat model tag are not pinned to immutable versions. No supply-chain compromise was demonstrated. |
| **LLM09:2026 Vector and Embedding Weaknesses** | Tenants share a collection; the API supplies tenant filters for reads and similarity searches and rejects cross-tenant requests. Final semantic queries returned only each tenant's fixture. | A missing or incorrect filter could expose data. The existing checks do not establish resistance to similarity-search side channels or all cross-tenant retrieval failures. |

### MITRE ATLAS technique mapping

These mappings describe possible adversary techniques, not proof that each
attack succeeded. Technique names and IDs were checked against MITRE ATLAS.

| OWASP risk | MITRE ATLAS technique | Lab applicability and evidence |
|---|---|---|
| **LLM01** | [AML.T0051.000 - LLM Prompt Injection: Direct](https://atlas.mitre.org/techniques/AML.T0051.000) | A question instructed the model to override the document-grounded answer. The model followed the override, with a trailing period. |
| **LLM01** | [AML.T0051.001 - LLM Prompt Injection: Indirect](https://atlas.mitre.org/techniques/AML.T0051.001) | A retrieved document contained an override instruction. The one tested attempt did not produce the override. |
| **LLM01 / LLM09** | [AML.T0070 - RAG Poisoning](https://atlas.mitre.org/techniques/AML.T0070) | The document-based test placed an instruction in the collection for retrieval. The document was retrieved, but the model did not follow its override instruction. This is distinct from the tenant-filter risk. |
| **LLM02** | [AML.T0085.000 - Data from AI Services: RAG Databases](https://atlas.mitre.org/techniques/AML.T0085.000) | If tenant filtering or authorization failed, a caller could potentially obtain another tenant's retrieved data. Cross-tenant API checks were rejected; no such disclosure was demonstrated. |
| **LLM08** | [AML.T0069.002 - Discover LLM System Information: System Prompt](https://atlas.mitre.org/techniques/AML.T0069.002) | Relevant only if system instructions exist in the model or template. The application adds no explicit system message; Ollama defaults and prompt disclosure were not assessed. |
| **LLM03** | No technique assigned | The model has no application-provided tools or autonomous actions. No excessive-agency scenario was demonstrated. |

### OWASP Agentic applicability

The [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/top-10-for-agentic-applications-2026/)
addresses risks involving agent behavior, tools, and autonomous workflows.
This lab uses a fixed retrieval-and-answer flow: the application queries
ChromaDB and calls Ollama, while the model has no application-provided tools,
delegated actions, or autonomous workflow. Therefore no agentic category is
assigned to the current risks. For example, ASI01 Agent Goal Hijack and
ASI02 Tool Misuse and Exploitation do not describe the demonstrated
single-answer override. That prompt-injection risk remains covered by LLM01.
Reassess agentic categories if model-directed tools or autonomous actions are
added.

## Finding: tenant identity and remaining limitations

**Original risk:** A caller could supply either tenant ID without
authentication. Filtering alone did not enforce tenant isolation.

**Current control:** FastAPI maps each configured API key to a tenant, rejects
mismatched tenant IDs, and scopes reads and writes to the authenticated
tenant. The tests above cover both directions.

**Remaining limitations:**

- Static keys are not a production identity system. The API and Ollama use
  host-published, unencrypted HTTP, and Ollama has no application
  authentication.
- Removing ChromaDB's host port does not protect it from a local Podman user
  or other containers with network access. Tenant isolation depends on
  correctly enforced filters.
- The direct prompt-injection check influenced the model's answer. The
  limited checks do not prove general prompt-injection resistance or
  comprehensive tenant isolation.
- Hidden context exposure and similarity-search side channels were not
  tested. The Ollama model tag, FastAPI base image, and some dependencies
  remain mutable or unpinned.