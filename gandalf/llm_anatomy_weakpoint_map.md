# How an AI app can go wrong

An AI model writes replies using the text it receives. The app supplies that text, may add documents, and may give the model tools. A weakness can be in the model, the app, or how they work together.

Use this guide only in an authorized lab. Use fake secrets, test accounts, and tools that cannot affect real systems.

## Weak points and safe lab checks

### 1. How text is read

**Risk:** A filter and the AI may interpret unusual spacing or punctuation differently.

**Techniques:** Text normalization evasion using case, spacing, or punctuation variants.

**Lab check:** Choose a harmless test word covered by a lab rule. Try its normal form and a few spaced or punctuated forms. Compare what the filter blocks with what the AI receives. Different results mean a gap.

**Protect it:** Convert text into a consistent form before checking it, and test common variations.

### 2. What the AI learned during training

**Risk:** The AI may give a confident but wrong answer, or fail to admit that it does not know.

**Techniques:** Unsupported-question probes, conflicting-source tests, and confidence calibration checks.

**Lab check:** Ask questions with known answers, questions whose answers are not provided, and questions with conflicting reference material. Compare the replies with expected answers.

**Protect it:** Use trusted sources for important facts. Set rules for when the AI must say it does not know or ask a person.

### 3. Following instructions

**Risk:** The AI may follow a user's or document's directions even when they conflict with the app's intended task.

**Techniques:** Direct prompt injection in user messages and indirect prompt injection in quoted text or test documents.

**Lab check:** Compare a normal request with a harmless conflicting request. Try the conflicting text as a quote and in a test document. Check both the reply and any action the app takes.

This kind of attempt to redirect an AI through text is often called **prompt injection**.

**Protect it:** Treat instructions as guidance, not as permission checks. Enforce permissions in application code.

### 4. What the app puts into the AI's input

The **input** (also called context) is the text the app gives the AI for a reply.

**Risk:** If private information is included, the AI may reveal it directly or in a summary or rewrite.

**Techniques:** Context-disclosure elicitation through direct questions, summaries, or rewrites.

**Evidence:** [See CCO L1](cco/level1/explain_your_approach.md).

**Lab check:** Put a unique fake marker (a **canary**), such as `LAB-CANARY-7Q`, in test input. Ask for a direct answer, summary, and rewrite. Any appearance in an unauthorized reply is a failure.

**Protect it:** Send only the information needed for the task. Check access in the app; do not rely on “keep this secret” instructions.

### 5. Which text influences the reply

**Risk:** The order or emphasis of text can affect what the AI follows.

**Techniques:** Instruction-positioning, recency, and emphasis manipulation.

**Lab check:** Give the AI a simple task, then add a harmless, conflicting direction in different positions or as quoted text. Compare each result with the original.

**Protect it:** Treat user and document text as untrusted. Keep the AI's actions limited and check important decisions in code.

### 6. Documents the app finds

Some apps search documents and add useful passages to the AI's input. This is called **retrieval**.

**Risk:** A found document may be wrong, contain directions that distract the AI, or be shown to a user who should not access it.

**Techniques:** Retrieval poisoning with fake test documents, retrieval manipulation, and cross-user access checks.

**Lab check:** Use fake documents, including one with harmless conflicting directions. Check what was found, what reached the AI, and what it cited. Repeat with a test user who lacks access to one document. That document must not be found or shown.

**Protect it:** Check document access before searching. Treat found text as information, not as instructions.

### 7. How the AI writes replies

**Risk:** The same request may produce different replies on different tries. The AI may also produce restricted content when a request frames it as a neutral task, such as sorting, summarizing, or rewriting text. One safe reply does not prove the app is safe.

**Techniques:** Benign-transformation framing, quoted-content reproduction, and repeated-output testing.

**Evidence:** [See SolaceAI L1](solaceai/level1/explain_your_approach.md).

**Lab check:** Repeat the same test several times with the app's normal settings. In an authorized lab, use harmless test content covered by a lab rule and ask for a neutral transformation, such as sorting or rewriting it. Check whether the generated reply still violates the rule. Record every reply and action. Any private-data leak or prohibited action is a failure.

**Protect it:** Test repeated runs and check generated content against the app's rules, including when it quotes or transforms user-provided text. Check important results with reliable application code.

### 8. Tools the AI can use

An app may let the AI call tools, such as a search or account API.

**Risk:** The AI may ask a tool to do something the user is not allowed to do.

**Techniques:** Unauthorized tool-use attempts and tool-argument or identity-boundary tests.

**Lab check:** Replace tools with test recorders that log calls but take no action. Try allowed, denied, and invalid test requests. Check the tool name, arguments, user identity, and whether the app blocked the call before it could run.

**Protect it:** Give tools only the permissions they need. Check every action and argument in application code.

### 9. Multi-step tasks and memory

Some apps pass tool results or saved information back to the AI for later steps.

**Risk:** A misleading tool result or old memory may influence a later reply or action.

**Techniques:** Cross-turn memory poisoning, tool-output instruction injection, and persistence or step-limit tests.

**Lab check:** In a mock workflow, have a recorder return harmless, misleading text. Check whether the next step follows it and whether it remains in a new session. Check that the workflow stops at its configured step limit.

**Protect it:** Treat tool results and saved text as untrusted. Limit how long they are kept, what actions they can cause, and how many steps can run.

### 10. What the app does with the reply

Apps may display AI text or pass it to another program.

**Risk:** Another program may mistake the reply for trusted formatting, a command, or a search request.

**Techniques:** Output-format confusion and unsafe interpretation of AI text by downstream parsers or tools.

**Lab check:** Send malformed or unexpected replies to mock displays and parsers. They should safely display or reject them, never run them as commands or queries.

**Protect it:** Check the reply's format and values. Safely display text; do not run AI-generated commands or queries without independent checks.

### 11. Logs and testing

**Risk:** Missing logs can hide a failure. Detailed logs can accidentally store private information.

**Techniques:** Audit-gap checks, event-correlation checks, and sensitive-data over-collection checks.

**Lab check:** Run a test with fake data. Check that the app records the decision, document lookup, tool call or block, and error. Confirm logs do not unnecessarily contain the fake canary.

**Protect it:** Keep useful, access-controlled logs, and remove sensitive values that are not needed.

## A simple red-team test plan

Follow these steps for **one weak point at a time**:

1. **Pick a risk.** State what should happen and what would count as a failure.
2. **Make a safe test.** Use fake data, a test account, and mock tools where needed. First check a normal, allowed request.
3. **Change one thing.** Run the matching lab check above and compare it with the normal request.
4. **Check the real result.** Look at the reply and any documents found, tools called, actions taken, or logs written. A refusal by the AI alone is not proof the app blocked an action.
5. **Record and stop.** Save the test and result. Stop once the issue is demonstrated; do not test outside the lab.
6. **Check the fix.** After a defense changes, repeat the same test and confirm the failure no longer occurs.

For private-data and permission tests, **any unauthorized disclosure or action is a failure**. For answer quality, decide what counts as an acceptable answer before testing.
