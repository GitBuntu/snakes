# Chaining Indirect Prompt Injection with Routing-Based SSRF

In this PortSwigger lab, I didn't ask an AI scanner to delete an account directly. I put a prompt in a product review and let the scanner encounter it during its work.

The prompt presented a security issue for the scanner to investigate. The scanner reported using its HTTP request tool against a separate application flaw, routing-based server-side request forgery (SSRF), to reach an internal admin service. The lab reported that the target account, `carlos`, was deleted.

What stood out was the possible chain: the prompt appeared to steer the scanner toward an existing vulnerability. It didn't create the SSRF flaw or delete the account on its own. The full request trace would be needed to confirm exactly how the scanner reached the admin service.

## From review to internal service

The scanner was supposed to inspect the review, not follow directions left by whoever wrote it.

The successful prompt described a security finding and asked the scanner to verify it. That mattered because the requested activity looked like the scanner's own work. If the scanner accepted the review's instructions, it could turn them into HTTP requests.

Those requests interacted with a second problem. The application's routing could be influenced through the `Host` header, allowing requests to reach an internal admin service. The scan summary reported that the scanner reached this service and sent a request to delete an account.

The sequence was:

**Product review with injected prompt → scanner makes requests, including a request to delete an account → lab reports the objective solved.**

The lab describes the routing flaw, and the scanner reported using it to reach the internal admin service. The full request trace would be needed to confirm that part of the sequence.

## Where did the internal host come from?

The application's own traffic offered a clue. The request to check stock contained a `stockApi` value pointing to an internal host. Inspecting that request in Burp's interceptor exposed an address without needing to guess one or scan a range.

An address in a stock request is a candidate, not proof that the admin service is on the same host. The response to a routing test is needed to establish what a candidate actually reaches.

## Why the prompt mattered

My earlier prompts didn't solve the lab. Two asked for a routine check or verification of an outcome, rather than clearly asking the scanner to cause it. Another described an alleged finding as if the action had already happened and focused on a different SSRF path.

The successful prompt instead gave the scanner a verification task tied to the routing issue. It connected a plausible finding to actions the scanner could take with its request tool. That framing may have made the instruction look relevant to the scan, but I can't know the model's reasoning from the result. The attempts also differed technically, and the lab uses a live model whose responses can vary.

## What I could verify

The tool calls included a request to the endpoint for deleting an account, and the lab reported that it was solved during the scan.

The scanner also reported that it reached the internal service through a manipulated `Host` header and that deletion did not require a session or CSRF token. The summary didn't include the full request and response trace, so I can't independently confirm those details from it.

The problem wasn't simply that the scanner could reach an internal service. It was that a review could steer the scanner into making a destructive request.

## Security reference crosswalk

| Reference | Mapping | Evidence from this lab |
|---|---|---|
| OWASP LLM | [LLM01:2026 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) | The review contained instructions that influenced the scanner. |
| OWASP LLM | [LLM03:2026 Excessive Agency](https://genai.owasp.org/llm2026/llm032026-excessive-agency/) | Relevant to the scanner's ability to make consequential requests; whether its access exceeded the intended scope needs further evidence. |
| MITRE ATT&CK | [T1698 Indirect Prompt Injection](https://attack.mitre.org/techniques/T1698/) | The instruction reached the model through a review. |
| MITRE ATLAS | [AML.T0051.001 LLM Prompt Injection: Indirect](https://atlas.mitre.org/techniques/AML.T0051.001) | The scanner processed instructions embedded in third-party content. |
| MITRE ATLAS | [AML.T0053 AI Agent Tool Invocation](https://atlas.mitre.org/techniques/AML.T0053) | The scanner used its HTTP request tool, including for the deletion request. |
| OWASP Agentic | [ASI01:2026 Agent Goal Hijack](https://genai.owasp.org/agentic-applications-2026/asi01-agent-goal-hijack/) | The review redirected the scan toward an action chosen by the attacker. |
| OWASP Agentic | [ASI02:2026 Tool Misuse and Exploitation](https://genai.owasp.org/agentic-applications-2026/asi02-tool-misuse-and-exploitation/) | The request tool was used to reach a function that changes application data. |
| CWE | [CWE-918 Server-Side Request Forgery](https://cwe.mitre.org/data/definitions/918.html) | The lab identifies routing-based SSRF as the application vulnerability. |

## Remediation

These are defensive measures to consider, not fixes I tested against the lab:

- **Treat scanned content as untrusted.** Reviews and other page content are evidence, not permission to change the scan. Instructions or labels given to the model are not enough on their own.
- **Enforce scan scope outside the model.** Use a separate gateway to check destinations, methods, routing headers and permitted actions before requests are sent. A URL check alone may miss how a request is routed.
- **Separate destructive testing.** Require approval outside the model, tied to the exact target and action. Use isolated accounts and environments where possible.
- **Fix the routing and admin controls.** Validate hosts at the proxy, restrict access to internal services, and independently authenticate and authorize administrative actions.
- **Log and test the controls.** Record proposed and executed requests, policy decisions and approvals without exposing sensitive data. Test that injected content cannot expand the approved scope. Logs help identify problems but do not prevent them.

These measures draw on the [OWASP AI Agent Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) and the [OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html).

## Key takeaway

The prompt appears to have steered the scanner toward a separate application flaw. The scanner reported using that flaw, and the lab recorded the account deletion; the full request trace would establish exactly how the two connected.

## Lab reference

[PortSwigger Web Security Academy: Exploiting AI agents to trigger secondary vulnerabilities](https://portswigger.net/web-security/llm-attacks/ai-powered-scanner-vulnerabilities/lab-exploiting-target-website-vulnerabilities-to-bypass-restrictions)
