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
Authorization testing remains to be done.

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

## Data flow and trust boundaries

This is a draft of the current data flow; final review remains for step 3:

```mermaid
flowchart LR
    U[Client] -->|TB1: request and tenant ID| API[FastAPI]
    API -->|Document text| EMB[Default embedding function]
    EMB -->|TB2: embedding and metadata| C[(Shared ChromaDB collection)]
    API -->|TB2: tenant-filtered retrieval| C
    C -->|TB2: documents and metadata| API
    API -->|TB4: question and retrieved documents| O[Ollama]
    O -->|TB4: generated answer| API
    API -->|TB1: response| U
    C -->|TB3: persistent storage| V[(ChromaDB volume)]
```

- **TB1:** The client supplies data and a tenant ID to the API. Neither is
  authenticated.
- **TB2:** FastAPI communicates with ChromaDB. ChromaDB is also published on
  a host port, so callers with network access may bypass FastAPI.
- **TB3:** ChromaDB writes persistent data to its volume.
- **TB4:** FastAPI sends the question and retrieved documents to Ollama and
  receives the generated answer.

## OWASP risk mapping

| Category | Lab risk | Status |
|---|---|---|
| LLM01: Prompt Injection | Retrieved documents could contain instructions intended to influence the assistant. | Generation is integrated; prompt injection remains to be tested. |
| LLM02: Sensitive Information Disclosure | Tenant data could be exposed through an unauthorized request or generated answer. | API authorization risk identified; RAG impact to test. |
| LLM03: Supply Chain | Untrusted or changed images, dependencies, or models could affect the lab. | Image digests are used for Ollama and ChromaDB; further review pending. |
| LLM08: Vector and Embedding Weaknesses | Shared-collection retrieval could return data across tenant boundaries. | Filtering tested; authorization remains unverified. |

Confirm the applicable OWASP reference and version before finalizing the
mapping.

## Finding: caller-supplied tenant identity

**Risk:** A caller can supply either tenant ID. The current API does not
authenticate the caller or verify that the caller is authorized for that
tenant. Filtering alone therefore does not enforce tenant isolation.

**Current evidence:** The API accepts `tenant_id` as request data and uses it
to select stored records. The manual checks above demonstrate filtering, not
authorization.

**Next step:** Test cross-tenant access and establish how tenant identity will
be authenticated and enforced. Prevent direct unauthorized access to
ChromaDB as well.