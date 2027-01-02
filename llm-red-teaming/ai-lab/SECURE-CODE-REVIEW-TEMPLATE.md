# Secure Code Review Template

This reusable Markdown worksheet is an **adaptation** of the
[OWASP Secure Code Review Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html),
not an official OWASP template. It supports a focused manual security
review of one entry point or a small change.

Copy this file into a lab and replace the placeholders. Trace only the code
needed for the chosen scope. Do not include real credentials or sensitive
data in the review.

## 1. Scope and context

- **Entry point or change:** [Describe and link]
- **Security objective:** [Describe]
- **Relevant architecture or threat model:** [Link]
- **Review boundaries and assumptions:** [Describe]

## 2. Trace the data

Follow untrusted inputs from their sources through processing and trust
boundaries to sensitive operations or outputs. Add rows as needed.

| Source or input | Processing and trust boundary | Sensitive operation or output | Code reference |
|---|---|---|---|
| [Describe] | [Describe] | [Describe] | [Link] |

## 3. Assess controls

Consider the controls relevant to the selected path, such as authentication,
authorization, validation, error handling, and safe handling of untrusted
data. Record what the code does and what remains uncertain.

| Control or security question | Code evidence | Assessment or gap |
|---|---|---|
| [Describe] | [Link] | [Describe] |

## 4. Record findings and evidence

Distinguish a confirmed finding from a potential issue or an untested
hypothesis. Explain the affected path, possible impact, and evidence or
verification needed. Record no findings if none were established within the
reviewed scope.

| Finding or hypothesis | Impact | Evidence or verification needed | Status |
|---|---|---|---|
| [Describe] | [Describe] | [Link or describe] | [Describe] |

**Review date, scope limitations, and next step:** [Record]
