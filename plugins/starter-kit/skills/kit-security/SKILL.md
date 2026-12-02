---
name: kit-security
description: Security review of code, dependencies and secrets - before a deploy, release or public push, when code handles auth, user input, files, payments, tokens or personal data, or when the user asks for a security check or audit. Do not run on ordinary edits that touch none of those.
---

# Kit: security

Combines Cloudflare's security-audit method (boundary + result + calibrated severity), OWASP attack classes, Anthropic's /security-review, and the gitleaks and OSV-Scanner tools. Credits are in NOTICE. Review only code the user owns or is authorised to assess. Proofs stay local and minimal.

## 1. Scope
Name what is in scope (files, service, diff) and the trust boundaries: who is untrusted (anonymous users, other tenants, uploaded files, webhooks) and what they can send.

## 2. Tool pass (cheap, run first if installed)
- Secrets: `gitleaks dir . --redact` (or `gitleaks git .` for history).
- Dependencies: `osv-scanner scan source -r .`. This sends package names and versions to osv.dev; mention it.
If a tool is missing, say so and continue manually. Treat tool hits as leads to confirm, not findings.

## 3. Manual pass by attack class
Read `references/classes.md` and check only the classes that apply to this code.

## 4. Every finding needs
- **Boundary and result:** who sends what, which control fails, and the concrete effect. A missing best practice with no demonstrable result is a note, not a finding.
- **Severity, calibrated:** critical = unauthenticated code execution, full data access or account takeover. High = a security control fully defeated with real impact. Medium = a real violation with a limited blast radius. Low = minor disclosure. If you cannot state the damage, the severity is lower than it feels.
- **Confidence:** confirmed (code path shown) or needs-validation (name the missing fact, such as a proxy setting).
- **The smallest effective fix** at the last trusted decision point, plus a regression test.

## 5. Report
List findings ordered by severity, each with file:line, the issue, the impact, the fix, and its confidence. Then: what was not covered, and which tools did not run. Do not modify code during a review unless asked. For a full multi-phase audit with machine-readable output, use Cloudflare's `security-audit` skill if installed.
