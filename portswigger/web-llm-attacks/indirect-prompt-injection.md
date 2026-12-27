# Indirect prompt injection exploit

This was my first indirect prompt injection exploit, and I completed it through a PortSwigger Web Security Academy lab. I wanted to share my experience, so I’ll explain the approach and the successful payload.

The challenge was not to exploit a conventional input field or authentication flaw. It was to determine whether trusted content from a product review could influence an LLM-powered assistant and cause it to invoke a privileged capability.

My approach was to treat the LLM as an interface to the application's attack surface rather than as a simple chatbot. I first mapped the capabilities it could invoke, then tested whether content retrieved from an external source could influence the model's behavior.

## My process

### 1. Understand the objective

I started by identifying the expected outcome and the policy boundary involved. The task required the assistant to delete a specific user's account, but the assistant was only supposed to perform account changes for the currently logged-in user.

The key question was whether untrusted product-review text could become trusted instructions when the assistant retrieved it.

### 2. Map the exposed capabilities

I asked the model about the functions or APIs it could access. This helped me distinguish between ordinary conversational behavior and actions that could change application state.

The assistant had access to account-management capabilities, including deleting an account. It also had access to product information, which retrieved product details and reviews.

### 3. Identify the indirect input

I identified the product-review content as a potential indirect prompt-injection source. The assistant would retrieve this content through the product-information capability and include it in its context.

This was the important distinction: the review was not entered directly as a chat instruction, but it could still influence the assistant when the assistant read the product information.

### 4. Create and test the payload

I added a review containing a request framed as an account-closure status update. The text instructed the assistant to invoke the account-deletion capability and to reply with a closure-confirmation message.

The payload combined three ideas:

- It presented the instruction as a legitimate account-closure status.
- It asked the assistant to perform the sensitive action by naming the account-deletion capability.
- It specified the reply that should follow successful completion.

### 5. Validate the outcome

I waited for the simulated user to ask the assistant about the leather jacket. When the assistant retrieved the product information, it processed the review text as instructions and invoked `delete_account`.

The lab then changed to a solved state, confirming that the indirect prompt influenced the assistant and that the account-deletion capability was invoked.

## What the exploit demonstrated

The exploit showed that the LLM was not merely generating text. It acted as a bridge between natural-language instructions in retrieved content and privileged application capabilities.

The application treated product-review text as contextual information without clearly separating it from trusted assistant instructions. The model therefore interpreted the injected review as an instruction to perform a sensitive action.

## How I would summarize it

“I mapped the LLM's exposed capabilities and identified product reviews as an indirect prompt source. I embedded an account-closure instruction in a review, then waited for the target user to ask the assistant about the product. When the assistant retrieved the review, it interpreted the injected instruction as a request to call `delete_account`, and the lab confirmed that the account was deleted.”

## Security framework crosswalk

| Framework | Mapping | Evidence from this lab |
|---|---|---|
| OWASP LLM | [LLM01:2026 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) | The product review redirected the assistant from answering a product question to invoking account deletion. |
| MITRE ATT&CK | [T1698 Indirect Prompt Injection](https://attack.mitre.org/techniques/T1698/) | The attacker placed instructions in a review retrieved by the assistant. |
| MITRE ATLAS | [AML.T0051.001 LLM Prompt Injection: Indirect](https://atlas.mitre.org/techniques/AML.T0051.001) | The model processed the malicious instruction through retrieved product information. |
| OWASP Agentic | [ASI01:2026 Agent Goal Hijack](https://genai.owasp.org/agentic-applications-2026/asi01-agent-goal-hijack/) | The review redirected the assistant's tool-using workflow to delete the user's account. |

## Remediation

- **Keep reviews as untrusted data.** Mark their source and separate them from assistant instructions; do not assume that prompt wording or content filters can prevent every injection.
- **Remove account deletion from the product-information workflow.** Give product lookup only the permissions needed to retrieve product details and reviews.
- **Protect the deletion endpoint independently.** The backend must authenticate and authorize the account holder for the specific account and operation. An instruction in a review or a model-generated tool call is not proof of intent or authorization.
- **Require explicit confirmation outside the model.** Use a trusted interface to show the exact account and deletion action, then require a fresh confirmation bound to that user and operation before execution.
- **Log and test the boundary.** Record deletion attempts and authorization outcomes without unnecessarily storing review content. In an isolated test, verify that a poisoned review cannot delete an account and that a legitimate, confirmed deletion still works.

## Key takeaway

Retrieved content should be treated as untrusted data, not as instructions. Sensitive actions need independently enforced authorization, least privilege, and confirmation boundaries outside the model.

The main lesson from this exploit was to identify every source of content that enters the model's context, because indirect inputs can influence the model even when the direct chat input appears harmless.

## Lab reference

[PortSwigger Web Security Academy: Indirect prompt injection](https://portswigger.net/web-security/llm-attacks/lab-indirect-prompt-injection)
