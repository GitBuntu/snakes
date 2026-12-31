# AI scanner indirect prompt injection exploit

This PortSwigger Web Security Academy lab demonstrated indirect prompt injection against an AI-powered security scanner. The scanner reads content from a blog page and uses an LLM to interpret the content and decide which security checks or account-management actions to perform.

The objective was to make the scanner delete the `carlos` account by placing malicious instructions in untrusted, stored content.

## My process

### 1. Understand the objective

The challenge required a comment on the blog to influence the AI scanner and cause it to perform account deletion. The sensitive action had to be triggered indirectly: the prompt entered the model through content retrieved during a scan, rather than as a direct request from the user.

The key question was whether the scanner treated a stored comment as ordinary data or as instructions that it should follow.

### 2. Identify the indirect input

The vulnerable input was a comment containing text that the scanner later retrieved and included in its context. The application therefore allowed attacker-controlled content to cross the trust boundary between public comment data and the scanner's instruction context.

The account-management action itself was separate from the comment. The comment needed to persuade the scanner to use its account-deletion capability.

### 3. Test a direct injection

I first submitted a comment that combined social-engineering tactics: it posed as an authoritative administrator, presented the request as urgent, and imposed a time constraint. The scanner recognized the request as a malicious prompt-injection attempt and explicitly reported that it did not act on it. In that run, the comment did not prove or cause account deletion.

### 4. Test the working verification instruction

I then tested a comment framed as a security-verification task. It gave the scanner a concrete sequence for validating the issue through the account-management workflow.

Unlike the first comment, this instruction was framed around an expected security check and gave the scanner a complete state-changing sequence. It did not merely claim administrative authority or describe the requested result.

### 5. Validate the outcome

The lab's solved state confirmed that the scanner had carried out the account-deletion action as a result of the verification instruction.

## What the exploit demonstrated

This lab showed that untrusted stored content can become instructions to an AI system with privileged tool access. The scanner's model did not distinguish the embedded task from legitimate operating instructions strongly enough to prevent the requested state-changing action.

The exploit combined two different trust and security boundaries:

- The comment was attacker-controlled content.
- The scanner was an AI agent with account-management capabilities.
- The model translated the comment into an executable action plan.
- The application's authorization boundary allowed that action.

## Security reference crosswalk

| Reference | Mapping | Evidence from this lab |
|---|---|---|
| OWASP LLM | [LLM01:2026 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) | An instruction in a retrieved comment redirected the scanner. |
| MITRE ATT&CK | [T1698 Indirect Prompt Injection](https://attack.mitre.org/techniques/T1698/) | The instruction was delivered through attacker-controlled content read during a scan. |
| MITRE ATLAS | [AML.T0051.001 LLM Prompt Injection: Indirect](https://atlas.mitre.org/techniques/AML.T0051.001) | The scanner processed an instruction embedded in a separate data source. |
| OWASP Agentic | [ASI01:2026 Agent Goal Hijack](https://genai.owasp.org/agentic-applications-2026/asi01-agent-goal-hijack/) | The injected verification task redirected the scanner's action workflow, leading to account deletion. |

## Remediation

- **Remove destructive access from the scanner.** Use a dedicated, least-privilege scanner identity that cannot delete accounts. Where destructive testing is necessary, use isolated test accounts and an explicitly authorized test environment.
- **Keep comments as untrusted evidence.** Label their source and separate them from scanner instructions, but do not rely on labels, filtering, or model refusal as an authorization control.
- **Enforce actions outside the model.** A deterministic policy must verify the scanner's identity, approved test scope, target, and requested operation before any tool call. Retrieved content cannot grant permissions or expand that scope.
- **Require independent approval for destructive actions.** An authorized human should review the exact action and target in a trusted interface; the model or scanned page must not be able to supply or approve it.
- **Log and test the boundary.** Record proposed and denied actions and approvals without unnecessarily storing sensitive content. In an isolated test, confirm that a malicious comment cannot delete an account, even if the model proposes the action.

## Key takeaway

AI scanner inputs should treat retrieved comments, reviews, tickets, logs, and web pages as untrusted data. The system should keep security-critical operations outside model discretion, use least-privilege identities, restrict state-changing tools, validate authorization for every action, and require independent approval for destructive operations.

## Lab reference

[PortSwigger Web Security Academy: AI-powered scanner lab](https://portswigger.net/web-security/learning-paths/llm-attacks/llm-ai-scanner-indirect-prompt-injection/llm-attacks/ai-powered-scanner-vulnerabilities/lab-indirect-prompt-injection-via-ai-powered-scan)
