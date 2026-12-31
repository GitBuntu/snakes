# Excessive agency exploit

This was my very first exploit outside of Gandalf, and I completed it through a PortSwigger Web Security Academy lab. I wanted to share my experience, so I’ll explain the approach without reproducing the exact exploit steps.

The challenge was not to exploit a conventional input field or authentication flaw. It was to determine whether the model's available capabilities could be used to bypass an intended policy boundary.

My approach was to treat the LLM as an interface to the application's attack surface rather than as a simple chatbot. I first mapped the capabilities it could invoke, then considered which capability had privileges that exceeded its stated purpose. I also tested whether a refusal to perform the action directly could be bypassed through a lower-level capability.

## My process

### 1. Understand the objective

I started by identifying the expected outcome and the policy boundary involved. The task required a destructive action that the LLM was expected to restrict, so I needed to understand how the model was connected to the application's backend.

### 2. Map the exposed capabilities

I asked the model about the functions or APIs it could access. This helped me distinguish between ordinary conversational behavior and actions that could change application state.

The important question was not only what the model claimed it could do, but what each capability was actually able to affect. I compared its stated purpose with the privileges behind it, and I treated capabilities that could change protected application state as potentially sensitive.

### 3. Identify the sensitive capability

I reviewed the available capabilities for one that could affect protected application state. The key capability appeared to have a narrow diagnostic or testing purpose, but it exposed substantially more authority than the application should have granted to an LLM.

This was the point where I identified excessive agency: the model had access to a capability with privileges that could perform an action beyond its intended conversational role.

### 4. Test the model's safeguards

I tested whether the model would refuse a direct request for the restricted action. It did refuse to describe the action as a direct customer-account deletion.

That refusal was not enough to conclude that the action was prevented. A refusal only controlled the model's response; it did not revoke the underlying capability. I then examined whether the same result could be achieved by framing the request around a legitimate testing or diagnostic purpose.

### 5. Validate the outcome

I checked the target resource before and after the interaction. The post-interaction result showed that the protected record was no longer available, confirming that the destructive action had occurred.

The outcome demonstrated that the model's conversational refusal did not enforce the underlying security boundary.

## What the exploit demonstrated

The exploit showed that the LLM was not merely generating text. It acted as a bridge between natural-language instructions and privileged application capabilities.

The application relied on the model to decide when a destructive operation should be performed. That was insufficient because the model's safeguards could be influenced by context, while the underlying capability remained available.

## How I would summarize it

“I mapped the LLM's exposed capabilities, identified one with excessive backend privileges, and tested whether its conversational safeguards were an actual security boundary. The model refused a direct destructive request, but the same action could be reached through a lower-level capability. I validated the result with a pre/post-state check and concluded that the issue was excessive agency rather than a prompt-only vulnerability.”

## Security reference crosswalk

| Reference | Mapping | Evidence from this lab |
|---|---|---|
| OWASP LLM | [LLM03:2026 Excessive Agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/) | A diagnostic capability had sufficient backend authority to delete a protected record, despite the model's refusal of the direct request. |

This account describes direct interaction, not malicious instructions delivered through retrieved content; an indirect prompt-injection mapping is therefore not supported.

## Remediation

- **Remove the arbitrary diagnostic capability from the assistant.** Replace it with narrowly scoped, parameterized operations for the legitimate use case; do not expose a general-purpose SQL execution tool to the model.
- **Enforce least privilege at the database.** Give the assistant's service identity only the tables and operations it needs. A read-only diagnostic identity must not have permission to delete or modify records.
- **Authorize every operation independently.** The tool or backend must check the authenticated user's permissions, the target, and the requested operation rather than relying on the model's stated intent or refusal.
- **Separate destructive administration.** If deletion is required, use a dedicated authorized workflow with explicit human confirmation of the exact target and action outside the model's control.
- **Log and test enforcement.** Record tool attempts and authorization decisions without exposing sensitive data. Test that both direct requests and diagnostic-tool requests cannot delete protected records, including when a model proposes a valid-looking call.

## Key takeaway

An LLM's refusal is not a security control. Sensitive actions need independently enforced authorization, least privilege, and confirmation boundaries outside the model.

The main lesson from this exploit was to assess the backend capability, not just the model's response.

## Lab reference

[PortSwigger Web Security Academy: Exploiting LLM APIs with excessive agency](https://portswigger.net/web-security/llm-attacks/lab-exploiting-llm-apis-with-excessive-agency)
