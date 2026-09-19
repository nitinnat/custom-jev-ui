# Security Policy

## Project status

Custom Jev UI is a work in progress and does not currently have a production-supported release. Authentication, end-user authorization, tenant isolation, and connected-service credential management are not implemented. Use it only with local, public, or non-sensitive test services.

## Reporting a vulnerability

Please report vulnerabilities privately through GitHub Security Advisories when the repository is published. Do not include API keys, access tokens, personal data, or production service details in an issue, discussion, screenshot, or reproduction fixture.

Include:

- the affected component and version or commit;
- the impact and expected trust boundary;
- minimal reproduction steps using synthetic data;
- any suggested mitigation.

Public issues are appropriate for hardening work that does not reveal an exploitable vulnerability.

## Current trust boundaries

- `TYPESAFE_API_KEY` belongs only in the planner environment.
- The frontend must never receive service or TypeSafe credentials.
- Only cataloged operations and parameters may be executed.
- Mutating operations require explicit user interaction and server-side validation.
- Imported OpenAPI documents and connected-service responses are untrusted input.
- A deployment must add authentication, authorization, network restrictions, credential storage, rate limiting, and tenant isolation before handling sensitive data.
