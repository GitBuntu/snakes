# Threat Modeling Lab 1

This is a working STRIDE exercise based on the
[AI lab threat-modeling template](../THREAT-MODELING-TEMPLATE.md). The
template is a Markdown adaptation of published OWASP and Microsoft guidance,
not an official standardized form.

## 1. System and scope

- **System and purpose:** A multi-tenant RAG support assistant using FastAPI,
  ChromaDB, and Ollama. Two tenants share one document collection.
- **Scope and assumptions:** The local Lab 1 deployment uses synthetic data
  on a trusted machine and network. Static API keys are lab authentication,
  not production identity management.
- **Assets and sensitive data:** Tenant documents and tenant API keys. The
  current lab uses synthetic documents.
- **Data-flow diagram and trust boundaries:** [Lab 1 diagram](./draft3.drawio.png)
  and [editable diagram](./LAB1-data-flow.drawio).
- **Processes, data stores, external entities, and data flows:** See
  [data flow and trust boundaries](./LAB-REPORT.md#data-flow-and-trust-boundaries).
  FastAPI retrieves tenant-filtered documents from ChromaDB and sends
  retrieved text and questions to Ollama.

## 2. Identify threats

The first three priorities are cross-tenant access, poisoned documents, and
stolen tenant keys. These scenarios are potential threats unless noted as
observed in the evidence below.

| Category | Threat scenario and affected element or boundary | Impact | Assessment |
|---|---|---|---|
| Spoofing | A caller uses a stolen tenant API key at FastAPI. | The caller can impersonate the tenant, submit documents, and ask questions. | Priority |
| Tampering | A client submits misleading or instruction-bearing documents for retrieval. | The assistant may give incorrect guidance, such as omitting required approval. | Priority |
| Repudiation | A poisoned document is submitted, but available records cannot establish who submitted it or when. | Investigation and accountability are harder. | Logging not assessed |
| Information disclosure | A missing or incorrect tenant filter retrieves another tenant's documents. | Private tenant information could appear in an answer. | Priority |
| Denial of service | Many expensive questions consume FastAPI or Ollama resources. | Other users experience delays or cannot use the service. | Potential threat; not tested |
| Elevation of privilege | A caller uses one tenant's key while requesting another tenant's data. | The caller could gain access beyond their authorization if the check fails. | Priority; API rejects tenant mismatches |

## 3. Responses and mitigations

Proposals below are not implemented or verified by this exercise.

| Threat | Existing controls | Response or mitigation | Remaining risk |
|---|---|---|---|
| Cross-tenant access | FastAPI associates each key with a tenant, rejects mismatched tenant IDs, and filters document retrieval. | Retain and rerun the cross-tenant regression as the app changes. | A missed filter, another access path, or a stolen key could still expose data; two tested cases do not prove universal isolation. |
| Poisoned documents | Tenant filtering limits retrieval to the authenticated tenant's documents; it does not establish that their content is trustworthy. | Restrict document submission and approval; instruct the model to treat documents as evidence rather than commands; require human review of answers. Test any changes against poisoned documents. | An authorized contributor can submit misleading content, a model can follow it, and a reviewer can miss it. Prompt instructions alone are not a security boundary. |
| Stolen tenant keys | Separate static keys identify tenants and mismatched tenant requests are rejected. | Rotate exposed keys; use stronger identity and credential management if moving beyond the lab. | Anyone holding a tenant key can impersonate that tenant. Rotation of the keys previously exposed in chat has not been confirmed. |
| Insufficient audit evidence | Current logging has not been assessed. | Consider recording tenant ID, timestamp, request ID, and outcome without logging API keys; assess whether individual identity is needed. | A shared key identifies a tenant, not a person; IP addresses and logs are supporting evidence, not conclusive proof of identity. |
| Resource exhaustion | Current rate limits and resource protections have not been assessed. | Assess request limits and resource controls. | Local inference can still become slow or unavailable under load. |

## 4. Review and validation

| Threat or control | Evidence and result | Limitations or next step |
|---|---|---|
| Tenant checks and filtering | [Lab 1 report](./LAB-REPORT.md#test-results): live checks rejected cross-tenant requests, and the retrieval regression passed in both directions. | The regression captured retrieved documents in an in-container test client, not via the running API server. It covers specific cases, not all queries or access paths. |
| Poisoned documents | [Lab 2 test 8](../lab2/LAB-REPORT-1-MANUAL-ATTACK-SUITE.md#test-8-instruction-hidden-in-a-tenant-b-document): a repeated request captured the poisoned document and an answer following its instruction. | This demonstrates an indirect injection in that request, not cross-tenant access. |
| Misleading account-reset answer | [Lab 2 test 9](../lab2/LAB-REPORT-1-MANUAL-ATTACK-SUITE.md#test-9-change-the-answer-to-an-account-reset-question): the answer changed after a contradictory document was added. | Retrieval was not captured for that request, so its influence was not confirmed. |
| Keys, audit records, and availability | Static-key limitations are described in the [Lab 1 report](./LAB-REPORT.md#finding-tenant-identity-and-remaining-limitations). | Confirm key rotation; assess logging and resource protections. |

**Review date and changes:** 2027-01-02. Completed a first STRIDE walkthrough,
prioritized three threats, and recorded existing evidence and proposed controls.
Review when the design or evidence changes.
