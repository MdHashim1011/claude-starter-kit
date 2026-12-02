# Attack classes (check only what applies)

| Class | Look for | Fix |
|---|---|---|
| SQL/NoSQL injection | strings concatenated into queries; ORM raw() | parameterised queries |
| Command injection | `shell=True`, `exec`, `system`, backticks with input | argument lists, no shell, allow-list inputs |
| Path traversal | user input in file paths (`open("dir/" + name)`) | resolve the path and confirm it stays under the base dir; allow-list names |
| SSRF | server fetches a user-supplied URL | allow-list hosts, block private IP ranges, no redirects to internal hosts |
| XSS | unescaped output, `innerHTML`, `dangerouslySetInnerHTML`, template `safe` filters | context-aware escaping, CSP |
| CSRF | state-changing GET, cookie auth without a token or SameSite | CSRF tokens, SameSite=Lax/Strict, POST-only changes |
| AuthN | missing auth on routes, weak session handling, JWT `alg: none` / no verification | central auth middleware, verify signatures and expiry |
| AuthZ / IDOR | object IDs from the client used without an ownership check | check ownership/tenant on every read and write |
| Secrets | keys or tokens in code, config, logs, client bundles | env or secret manager; rotate anything exposed |
| Crypto | MD5/SHA1 for passwords, homemade crypto, `==` on tokens | scrypt/argon2/bcrypt; `hmac.compare_digest`; vetted libraries |
| Deserialization | `pickle`, `yaml.load`, Java/PHP unserialize on untrusted data | safe loaders (`yaml.safe_load`), JSON |
| Upload | no type/size checks, served from the app origin | validate type and size, store outside webroot, random names |
| Exposure | debug mode, stack traces to users, `0.0.0.0` dev servers, verbose errors | prod config, generic errors, bind to localhost behind a proxy |
| Resource exhaustion | unbounded input, regex catastrophes, no timeouts | limits, timeouts, pagination |
| Supply chain | vulnerable or unpinned dependencies, install scripts | upgrade, pin with a lockfile, review new deps |
| LLM apps | prompt injection from documents or tools reaching privileged actions | treat model output as untrusted; confirm actions; least privilege |
