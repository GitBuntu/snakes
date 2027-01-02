# Trivy: Lab 1

The [Lab 1 FastAPI image report](./trivy-fastapi-report.txt) records Trivy's
high and critical vulnerability results. For local setup and scan commands,
see the [project Trivy guide](../../../TRIVY-README.md).

## Initial triage: CVE-2026-45829

- **Scanner result:** Trivy reports ChromaDB 1.5.9 in the FastAPI image as
  affected and rates the finding critical. The same issue appears more than
  once in the report; repeated rows are not separate vulnerabilities.
- **Advisory:** The [GitHub advisory for CVE-2026-45829](https://github.com/advisories/GHSA-f4j7-r4q5-qw2c)
  lists versions 1.0.0 through 1.5.9 as affected. As checked on
  2026-12-31, it lists no patched version.
- **Research:** [HiddenLayer's research article](https://www.hiddenlayer.com/research/chromatoast-served-pre-auth)
  explains the reported vulnerability. It is a research article, not the
  GitHub advisory; neither is a ChromaDB vendor advisory.
- **Lab context:** The FastAPI image installs ChromaDB 1.5.9 as a Python
  dependency and uses a ChromaDB HTTP client. The ChromaDB server runs in a
  separate container. This report covers the FastAPI image, not that server
  image.
- **Assessment:** The package/version match is supported, but exploitability
  in Lab 1 has not been established. The advisory concerns ChromaDB's Python
  server; the separate server container's implementation and reachability
  have not been verified for this triage.
- **Suggested next step:** Identify the separate server image's implementation
  and assess its reachable paths before deciding what action is warranted.
  This is a suggested investigation, not an official required step; a
  procedure for completing it has not been verified.

The scanner result is a lead for investigation, not proof that the lab can
be exploited. No live exploit test or fix was performed as part of this
triage.

## Initial triage: CVE-2026-120506

- **Scanner result:** Trivy reports orjson 3.13.0 in the FastAPI image as
  affected and rates the finding critical. Its fixed-version field is blank.
- **Advisory:** The [advisory linked by Trivy](https://avd.aquasec.com/nvd/cve-2026-120506)
  describes a heap buffer overflow during serialization of nested JSON
  arrays. Its affected versions include 3.13.0; no patch was listed when
  reviewed on 2026-12-31.
- **Lab context:** A workspace search for `orjson` returned no results. This
  does not rule out use through another dependency.
- **Assessment:** Reachability and exploitability in Lab 1 remain unverified.
  No live exploit test or fix was performed as part of this triage.

## Conclusion

This README is an initial investigation record and a starting point for
further triage. It is not a completed assessment: exploitability of either
finding remains unverified, and no verified procedure for the suggested
ChromaDB investigation is provided.
