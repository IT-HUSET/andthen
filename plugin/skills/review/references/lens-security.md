# Lens: Security Review

Rubric for reviewing implementation, config, infrastructure, and supply-chain artifacts for security defects – source, config, IaC, CI/CD workflows, lockfiles, and deployment manifests, excluding generated and vendored noise unless lockfile changes are themselves the surface (supply-chain review).


## Escalation Triggers

Any one pulls `security` into a lens set resolved without `--mode`:

- auth/session/authz (login, JWT, OAuth, RBAC, password); payments/money; secrets/credentials/keys/crypto.
- network-exposed handlers (HTTP/GraphQL/gRPC/webhooks/consumers) and user-input/file-upload parsing; LLM/agent/RAG/tool-call flows.
- IaC/CI-CD/deploy/lockfile/supply-chain; native or cross-platform mobile surface (keychain/keystore, deep links, cert pinning, biometric, IAP).


## Coverage Focus

The security surfaces are each external-data source/sink pair, auth/authz boundary, secret-handling path, and OWASP-aligned attack surface in scope, each with an attacker-shaped falsifier.
A primary surface left unattacked is a finding.
A checklist the project supplies applies only to matching surfaces.


## Trust-Boundary Analysis

Trace each external-data source in scope through the changed code to the sink that consumes it, and judge whether the validation between them is sufficient for that sink.
Sources include AI/agent flows, tool results, logs, error output, third-party API responses and queue messages, and sinks include prompt templates and log lines.
Report one finding per source/sink pair where validation is missing, weak, or inconsistently applied, under its OWASP category.


## Verification Evidence

Run the security checks the project already wires up – SAST or security-ruled linters, dependency audit, secret scanning, IaC/container scanning, security-relevant test suites – reusing an orchestrator's fresh results, and report which ran and which were skipped and why.
Their hits are input to the trust-boundary analysis, never findings.
A scanner that failed or could not be interpreted forbids a clean review.


## Findings Filter Values

Role `Findings Filter reviewing security review findings`; calibration this lens's § Findings Output; questions: is the source/sink path real, does the severity reflect the exposure level (public / authenticated / internal / admin / VPN), could a mitigation exist upstream or downstream of the changed code, is this a known false-positive shape (test fixture, intentional eval, framework-provided escape)?


## Findings Output

Exposure calibration on the unified scale:
- **CRITICAL**: public endpoint, untrusted input reaching a dangerous sink, secret committed to the repo, auth bypass
- **HIGH**: a low-privilege authenticated user can escalate, missing rate limit on an auth endpoint, weak crypto primitive for non-trivial data
- **MEDIUM**: admin-only endpoint without input validation, an unsafe pattern that needs another bug to exploit, a hardening gap
- **LOW**: defense-in-depth opportunity, security-relevant cleanup, missing best practice without a concrete threat model

Exposure then modifies what the scale placed:

| Exposure tier | Modifier |
|---|---|
| Public unauthenticated | Base severity stands; most CRITICAL findings live here. |
| Authenticated low-privilege | Holds where the defect escalates privilege; one tier down where it reaches only the actor's own data. |
| Authenticated high-privilege / admin | One tier down, unless the defect creates persistence – backdoor admin, key written to storage, scheduled job. Persistence holds. |
| Internal-only / VPN-gated | One tier down, never below LOW for a real defect; file it as hardening. |
| Build / CI / supply-chain | Holds. |

Two shapes get over-escalated on category rather than exposure, and both are MEDIUM:

- **A missing CSRF check on `/admin/internal/cache-flush`** – two trust gates (admin SSO, corporate VPN) and a low-impact sink make it a hardening gap, not a CRITICAL; the same missing check on a public state-changing endpoint is one.
- **A transitive CVE in the lockfile whose affected function the project never calls** – name the dependency and recommend the bump, but severity follows a traced call path, not the advisory's own rating. Trace one and the finding is HIGH.

If the change dismisses an auth, injection or secret issue in a changed file as pre-existing, flag the dismissal as HIGH by default.
