"""Production / system vulnerability scenarios (written for the site)."""

ITEMS = [
    dict(topic='security', q='Scenario: A pen test reports SQL injection on a search endpoint. How did it happen and how do you fix it?', md='''
User input was concatenated into SQL, so input like `' OR '1'='1` changed the query.

```java
// vulnerable
em.createQuery("select u from User u where u.name = '" + name + "'");
// safe: bind parameters
em.createQuery("select u from User u where u.name = :n").setParameter("n", name);
```

- Always use **prepared statements / bind parameters** (JPA, JdbcTemplate `?`, Spring Data methods).
- Dynamic `ORDER BY` columns: map from an **allow-list**, never insert raw input.
- DB user with least privilege (no DDL, no access to other schemas).
- Add SAST (Sonar, Semgrep) and DAST (OWASP ZAP) in CI.
'''),
    dict(topic='security', q='Scenario: Users can view other users\' orders by changing the id in the URL (/orders/1234). What is this and how do you fix it?', md='''
**IDOR / Broken Object Level Authorization** — #1 in the OWASP API Top 10. Authentication is fine, authorization of the object is missing.

```java
@GetMapping("/orders/{id}")
public OrderDto get(@PathVariable UUID id, @AuthenticationPrincipal Jwt jwt) {
    return orders.findByIdAndCustomerId(id, jwt.getSubject())     // owner check in the query
                 .orElseThrow(NotFoundException::new);             // 404, do not reveal existence
}
```

- Check ownership on **every** object access (or `@PreAuthorize` with a permission evaluator).
- Random UUIDs make guessing harder but are **not** a fix.
- Add tests: user A requesting user B's resource must fail.
'''),
    dict(topic='security', q='Scenario: A JWT-secured API is exploited. What JWT mistakes do attackers abuse and how do you prevent them?', md='''
| Mistake | Fix |
|---|---|
| Accepting `alg: none` or switching RS256→HS256 | pin the expected algorithm in the decoder |
| Weak HS256 secret | long random secret or use RS256/ES256 with a key pair |
| Not checking `exp`, `iss`, `aud` | validate all standard claims |
| Long-lived access tokens, no revocation | 5–15 min access token + rotating refresh token, deny-list on logout |
| Token in localStorage (XSS steals it) | HttpOnly, Secure, SameSite cookie or BFF pattern |
| Sensitive data in payload | JWT is only signed, not encrypted: keep PII out |
'''),
    dict(topic='security', q='Scenario: An attacker makes your server call http://169.254.169.254 through an "import from URL" feature. What is this and how do you stop it?', md='''
**SSRF (Server-Side Request Forgery)**: the server fetches an attacker-chosen URL, reaching internal services or cloud metadata (credentials).

- Allow-list domains/schemes; reject IP literals, private ranges (10/8, 172.16/12, 192.168/16, 127/8, 169.254/16) **after DNS resolution** (and on redirects).
- Disable redirects or re-check each hop.
- On AWS, enforce **IMDSv2** (token required) and least-privilege IAM roles.
- Run fetchers in an isolated network with egress rules.
'''),
    dict(topic='security', q='Scenario: Secrets (DB password, API keys) were found committed in Git. What do you do now and how do you prevent it?', md='''
### Now
- **Rotate** every exposed secret immediately (deleting the commit is not enough; clones and forks have it).
- Check logs for use of the leaked keys; revoke sessions/tokens.
- Remove from history (`git filter-repo`) and force-push only after rotation.

### Prevent
- Secrets in Vault / Secrets Manager / K8s Secrets, injected at runtime.
- Pre-commit and CI secret scanning (gitleaks, GitHub secret scanning, push protection).
- Short-lived credentials (IAM roles, workload identity) instead of static keys.
'''),
    dict(topic='security', q='Scenario: A critical CVE is announced in a library you use (like Log4Shell). How do you respond?', md='''
- **Find exposure** fast: SBOM / dependency scanning (OWASP Dependency-Check, Snyk, Dependabot) to list every service and version using it.
- **Mitigate** quickly: WAF rules, config flags (e.g. disabling lookups), block outbound traffic the exploit needs.
- **Patch**: bump the version (Maven `dependencyManagement` / BOM to force transitive versions), rebuild, redeploy through the pipeline.
- **Verify**: rescan images, check logs for exploitation attempts, rotate secrets if compromised.
- Afterwards: automate dependency updates and image scanning in CI so the next one is hours, not weeks.

```xml
<dependencyManagement><dependencies>
  <dependency><groupId>org.apache.logging.log4j</groupId><artifactId>log4j-core</artifactId><version>2.24.3</version></dependency>
</dependencies></dependencyManagement>
```
'''),
    dict(topic='security', q='Scenario: Your login endpoint is being hit by credential stuffing (millions of leaked username/password pairs). How do you defend?', md='''
- **Rate limit** per IP, per account and per device fingerprint; exponential backoff after failures.
- **MFA**, and step-up challenges for risky logins (new device/location).
- Check passwords against breached-password lists; strong hashing (**bcrypt/argon2**) with per-user salt.
- Same generic error for "wrong user" and "wrong password" (no user enumeration).
- Bot protection (WAF bot rules, CAPTCHA only after suspicion), alerting on spikes of failed logins.
'''),
    dict(topic='security', q='Scenario: User-entered comments run JavaScript in other users\' browsers. What is it and how do you fix it?', md='''
**Stored XSS**.

- **Encode output** for its context (HTML, attribute, JS, URL). React/Thymeleaf escape by default; never use `dangerouslySetInnerHTML`/`th:utext` with user data.
- If rich text is required, sanitize with an allow-list (OWASP Java HTML Sanitizer, DOMPurify).
- **Content-Security-Policy** header to block inline scripts.
- HttpOnly cookies so scripts cannot read session tokens.
'''),
    dict(topic='security', q='Scenario: A logged-in user visits a malicious site that silently submits a money-transfer form to your app. What is this and how do you prevent it?', md='''
**CSRF**: the browser sends the user's cookies automatically with the forged request.

- Cookie-based sessions: keep Spring Security's **CSRF tokens** on, and `SameSite=Lax/Strict` cookies.
- Stateless APIs using `Authorization: Bearer` headers are not exposed the same way (browsers do not add the header automatically) — that is why CSRF is often disabled there, **only** there.
- Require re-authentication or OTP for sensitive actions.
'''),
    dict(topic='security', q='Scenario: An API returns full user objects, including password hashes and internal flags. What vulnerability is this and how do you prevent it?', md='''
**Excessive data exposure** (and often **mass assignment** on the way in, where a client sets `"role":"ADMIN"` in a request body).

- Never return or bind **JPA entities** directly; use request/response **DTOs** with only allowed fields.
- `@JsonIgnore` is a last line, not the design.
- Review responses in contract tests; filter by role on the server, not in the UI.
'''),
    dict(topic='security', q='Scenario: Production logs contain card numbers, passwords and tokens. Why is it a problem and how do you fix it?', md='''
Logs are widely accessible and kept long, so they become a data breach (and a PCI-DSS/GDPR violation).

- Never log request bodies/headers blindly; mask fields (`card`, `password`, `Authorization`) in a logback/log4j layout or a Jackson mixin.
- Log ids (orderId, traceId), not personal data.
- Restrict log access; set retention; purge what leaked and rotate exposed tokens.
- Also prevent **log injection**: encode user input in logs (newlines can forge entries).
'''),
    dict(topic='security', q='Scenario: Your public API is being hammered and costs explode (or the service falls over). How do you protect it?', md='''
**Unrestricted resource consumption** (OWASP API #4) / DoS.

- Rate limiting and quotas per API key/user at the gateway (token bucket in Redis).
- Limit request size, page size (`max 100`), upload size, query complexity (GraphQL depth).
- Timeouts everywhere; reject early (validate before heavy work).
- CDN + WAF / DDoS protection (CloudFront + Shield, Cloudflare).
- Autoscaling with an upper bound and budget alarms.
'''),
    dict(topic='security', q='Scenario: Spring Boot Actuator endpoints (/actuator/env, /heapdump) are reachable from the internet. What is the risk and fix?', md='''
`/env` and `/heapdump` can leak secrets; `/shutdown` or `/loggers` can change behaviour.

```yaml
management.endpoints.web.exposure.include: health,info,prometheus
management.server.port: 8081            # internal port, not exposed via ingress
management.endpoint.health.show-details: when_authorized
```

- Protect the rest with Spring Security (admin role) and network rules.
- Same idea for Swagger UI, H2 console, debug endpoints: off or protected in production.
'''),
    dict(topic='security', q='Scenario: A file upload feature lets users upload any file. What can go wrong and how do you make it safe?', md='''
Risks: uploading a web shell, path traversal (`../../etc/passwd`), huge files (DoS), malware served to others, XXE in XML/Office files.

- Allow-list extensions **and** check content type/magic bytes; limit size.
- Generate your own file name (UUID); never use the client path.
- Store outside the web root, ideally in S3 with private ACL; serve via pre-signed URLs and `Content-Disposition: attachment`.
- Virus-scan asynchronously; disable external entities in XML parsers.
'''),
    dict(topic='security', q='Scenario: Java deserialization of untrusted data. Why is it dangerous and what do you do?', md='''
`ObjectInputStream.readObject()` on attacker data can trigger **gadget chains** in classpath libraries → remote code execution.

- Do not deserialize untrusted Java-serialized data; use JSON/Protobuf with explicit DTOs.
- If unavoidable: **deserialization filters** (`ObjectInputFilter`, `jdk.serialFilter`) with an allow-list.
- Jackson: never enable default typing for untrusted input (`activateDefaultTyping`), or use a strict `PolymorphicTypeValidator`.
- Keep libraries patched.
'''),
    dict(topic='security', q='Scenario: The security team asks you to harden a Docker image and Kubernetes deployment. What do you change?', md='''
- Small base images (distroless / alpine / JRE-only), multi-stage build, no build tools or shells in the final image.
- Run as **non-root**, read-only root filesystem, drop Linux capabilities, `allowPrivilegeEscalation: false`.
- Scan images in CI (Trivy, Grype); pin versions; sign images.
- Resource limits, NetworkPolicies (deny by default), secrets from a secret store, RBAC least privilege for service accounts.

```yaml
securityContext:
  runAsNonRoot: true
  readOnlyRootFilesystem: true
  allowPrivilegeEscalation: false
  capabilities: { drop: ["ALL"] }
```
'''),
    dict(topic='security', q='Scenario: Your API allows CORS from "*" with credentials. Why is this a problem?', md='''
Any site could call your API from a victim's browser and read the response with their cookies.

- Allow only known origins; never reflect the `Origin` header blindly.
- Browsers reject `*` together with credentials, which is why devs "fix" it by reflecting origins — that is the vulnerability.

```java
config.setAllowedOrigins(List.of("https://app.example.com"));
config.setAllowCredentials(true);
config.setAllowedMethods(List.of("GET", "POST"));
```
'''),
    dict(topic='security', q='Scenario: How do you design for a breach: an attacker already has access to one service. How do you limit the damage?', md='''
- **Zero trust**: every service authenticates callers (mTLS / JWT), no implicit trust inside the network.
- Least privilege: each service has its own DB user and IAM role, only the tables/buckets it needs.
- Network segmentation (NetworkPolicies, security groups).
- Encrypt sensitive data at rest with keys in KMS; tokenize card data.
- Audit logs to a separate, append-only account; alerts on unusual access.
- Incident runbook: isolate, rotate credentials, forensic snapshot, notify.
'''),
    dict(topic='security', q='Scenario: Walk through the OWASP Top 10 and give one prevention for each.', md='''
| Risk | Prevention |
|---|---|
| Broken access control | check ownership/roles on the server for every request |
| Cryptographic failures | TLS everywhere, bcrypt/argon2 for passwords, KMS-managed keys |
| Injection (SQL, command, LDAP) | parameterized queries, input allow-lists |
| Insecure design | threat modelling, rate limits, secure defaults |
| Security misconfiguration | hardened configs, no default creds, disable debug endpoints |
| Vulnerable components | dependency and image scanning, fast patching |
| Identification & auth failures | MFA, lockout/rate limit, secure session handling |
| Software & data integrity | signed artifacts, verified CI/CD pipeline, no unsafe deserialization |
| Logging & monitoring failures | central audit logs and alerts on suspicious activity |
| SSRF | URL allow-lists, block internal ranges, IMDSv2 |
'''),
    dict(topic='security', q='Scenario: Passwords are stored with SHA-256 in your user table. Is that OK?', md='''
No. Fast hashes allow billions of guesses per second on GPUs.

- Use a slow, salted **adaptive** hash: **bcrypt**, **scrypt** or **argon2id**.
- Spring: `PasswordEncoderFactories.createDelegatingPasswordEncoder()` stores `{bcrypt}...` and lets you upgrade algorithms; re-hash on next login.
- Never encrypt passwords (reversible) and never log them.
'''),
]
