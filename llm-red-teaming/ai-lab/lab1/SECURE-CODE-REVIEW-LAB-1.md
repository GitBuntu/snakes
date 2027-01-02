# Secure Code Review Lab 1

This is a working manual-review exercise based on the
[AI lab secure-code-review template](../SECURE-CODE-REVIEW-TEMPLATE.md).
The template is an adaptation of OWASP guidance, not an official OWASP
form. This is a focused walkthrough, not a complete security audit.

## 1. Scope and context

- **Entry point:** [`GET /ask`](./app/main.py).
- **Security objective:** Review how caller-controlled input and retrieved
  documents reach the retrieval query and Ollama prompt, including the
  tenant access checks along that path.
- **Relevant architecture or threat model:** [Lab 1 data-flow diagram](./draft3.drawio.png)
  and [Threat Modeling Lab 1](./THREAT-MODELING-LAB-1.md).
- **Review boundaries and assumptions:** Focus on `/ask` and the functions
  it calls for tenant identification and authorization. Follow related
  behavior only as needed. The lab uses synthetic data.

## 2. Trace the data

Starting points for the exercise are the API key header, the tenant ID and
question supplied to `/ask`, and the documents returned by ChromaDB. Trace
their processing and boundaries to the query, the Ollama request, and the
response. Do not record actual API keys.

| Source or input | Processing and trust boundary | Sensitive operation or output | Code reference |
|---|---|---|---|
| API key header | Compared with the configured keys; the application maps a valid key to a tenant. | Missing or invalid keys receive HTTP 401. | [Authentication](./app/main.py#L38) |
| Requested tenant ID | Compared with the authenticated tenant before retrieval. | A mismatch receives HTTP 403. | [Tenant check](./app/main.py#L48) |
| Question | Client-supplied text becomes the ChromaDB search query and part of the Ollama message. | Search and model response may be influenced by the question. | [`/ask`](./app/main.py#L58) |
| Retrieved documents | ChromaDB is queried with the authenticated tenant's filter; the returned document text is included in the Ollama message. Clients can submit documents. | Untrusted document content may influence the answer. | [Query and prompt](./app/main.py#L61), [document submission](./app/main.py#L117) |
| Ollama response | The app checks the response structure and that content is a non-empty string. | The content is returned to the caller. | [Response validation](./app/main.py#L104) |

## 3. Assess controls

Review the selected path's tenant authentication and authorization,
retrieval filtering, and handling of untrusted questions and documents.
Record what the code does and any gaps or uncertainties.

| Control or security question | Code evidence | Assessment or gap |
|---|---|---|
| Authentication | [Key comparison](./app/main.py#L38) maps a configured key to a tenant. | Static keys identify tenants, not individual users; a stolen key can impersonate its tenant. |
| Authorization | [`require_tenant`](./app/main.py#L48) rejects a requested tenant that differs from the authenticated tenant. | A mismatch is denied, rather than silently returning the caller's own documents. |
| Retrieval filtering | [`collection.query`](./app/main.py#L61) filters on the authenticated tenant. | This limits results from the shared collection, but does not make the tenant's document content trustworthy. |
| Untrusted input | [Prompt construction](./app/main.py#L79) puts retrieved documents and the question in one user message. | The model can treat instructions in those inputs as directions. |
| Response validation | [Validation](./app/main.py#L104) checks the structure and non-empty content. | It does not establish that the answer is correct or safe. |

## 4. Record findings and evidence

Distinguish observed code behavior from a potential issue or an untested
hypothesis. Use the existing report and tests as context, not as proof that
the whole path is secure.

- [Lab 1 report](./LAB-REPORT.md)
- [Tenant authentication tests](./tests/test_tenant_auth.py)
- [`/ask` tests](./tests/test_ask.py)
- [Cross-tenant retrieval regression](./tests/test_cross_tenant_retrieval.py)

| Finding or hypothesis | Impact | Evidence or verification needed | Status |
|---|---|---|---|
| Prompt content can redirect the answer (medium). | The assistant may return incorrect or attacker-chosen information. | A [direct Lab 1 test](./LAB-REPORT.md#test-results) followed an override. In [Lab 2 test 8](../lab2/LAB-REPORT-1-MANUAL-ATTACK-SUITE.md#test-8-instruction-hidden-in-a-tenant-b-document), a repeated request captured the poisoned document and an answer following its instruction. | Observed for those requests; neither result demonstrates cross-tenant disclosure. |
| Incorrect tenant checks or filtering could disclose another tenant's documents. | A tenant could receive another tenant's information. | [Lab 1's cross-tenant regression](./LAB-REPORT.md#cross-tenant-semantic-retrieval-regression---2026-12-29) reported passing in both directions and captured retrieval results. | Potential issue, not demonstrated by those checks. The regression used an in-container test client, not the running API server, and does not cover every query or access path. |

**Review date, scope limitations, and next step:** 2027-01-02. Reviewed the
`/ask` path and relevant tenant checks, using existing reports as evidence;
tests were not rerun during this walkthrough. The normal `/ask` response
does not expose retrieved documents, so an answer alone cannot prove what was
retrieved. For future changes, rerun the regression and capture both retrieval
and response when testing prompt injection. Consider document approval,
model instructions treating documents as evidence rather than commands, and
human review for consequential answers; these are proposals, not verified
controls. Prompt wording alone is not a security boundary.
