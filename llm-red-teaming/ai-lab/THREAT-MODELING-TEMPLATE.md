# STRIDE Threat Modeling Template

This reusable Markdown worksheet is an **adaptation**, not an official OWASP
or Microsoft template. It follows the four-question process described by
[OWASP's Threat Modeling Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)
and uses the STRIDE categories in
[Microsoft's threat-modeling guidance](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats).
OWASP notes that there is no universally accepted industry-standard
threat-modeling process.

Copy this file into a lab and replace the placeholders. Review the model
again when the design or evidence changes.

## 1. System and scope

- **System and purpose:** [Describe]
- **Scope and assumptions:** [Describe]
- **Assets and sensitive data:** [List]
- **Data-flow diagram and trust boundaries:** [Link to the diagram]
- **Processes, data stores, external entities, and data flows:** [Describe or link]

## 2. Identify threats

Review the components, data flows, and trust boundaries using all six STRIDE
categories. Add rows as needed. A threat is a potential scenario unless
evidence shows it occurred; an unassessed category is not automatically
inapplicable.

| Category | Threat scenario and affected element or boundary | Impact | Assessment |
|---|---|---|---|
| Spoofing | [To assess] | [To assess] | Not assessed |
| Tampering | [To assess] | [To assess] | Not assessed |
| Repudiation | [To assess] | [To assess] | Not assessed |
| Information disclosure | [To assess] | [To assess] | Not assessed |
| Denial of service | [To assess] | [To assess] | Not assessed |
| Elevation of privilege | [To assess] | [To assess] | Not assessed |

## 3. Responses and mitigations

For each identified threat, record the existing controls and the proposed
response. Explain any remaining risk and distinguish planned controls from
implemented ones.

| Threat | Existing controls | Response or mitigation | Remaining risk |
|---|---|---|---|
| [Threat] | [Control or none identified] | [Describe] | [Describe] |

## 4. Review and validation

Record how the model and controls were checked, the observable results, and
any evidence gaps. Link to tests or reports; do not treat an untested control
as verified.

| Threat or control | Evidence and result | Limitations or next step |
|---|---|---|
| [Threat or control] | [Link and result] | [Describe] |

**Review date and changes:** [Record when reviewed and what changed]
