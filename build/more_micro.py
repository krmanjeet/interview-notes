"""More microservices scenario questions (written for the site)."""

ITEMS = [
    dict(topic='microservices', q='Scenario: One downstream service is slow and now every service in the call chain is timing out (cascading failure). How do you stop it?', md='''
Threads pile up waiting on the slow service, pools exhaust, and callers of callers fail too.

### Defences, in order
- **Timeouts** on every remote call (connect + read), shorter than the caller's own timeout.
- **Circuit breaker**: fail fast once the error/slow-call rate passes a threshold.
- **Bulkhead**: separate thread pool / semaphore per downstream so one dependency cannot eat all threads.
- **Fallback**: cached value, default, or "accepted, will process later".
- **Load shedding** at the edge (rate limit, 503 + Retry-After) instead of queueing forever.

> Timeout budget: if the API must answer in 2 s and calls 3 services in sequence, each gets well under 700 ms, not the default 30–60 s.
'''),
    dict(topic='microservices', q='Scenario: A request fails somewhere across 8 services. How do you find where and why?', md='''
- **Distributed tracing** (OpenTelemetry / Micrometer Tracing → Jaeger/Tempo/Zipkin): one `traceId` across all hops shows which span is slow or failed.
- **Correlation id in logs**: put `traceId` in the MDC so every log line can be searched by it.
- **Structured JSON logs** in a central store (ELK, Loki, CloudWatch).
- **Metrics** (RED: rate, errors, duration) per endpoint and per dependency to spot the bad service first.

```yaml
management.tracing.sampling.probability: 0.1
logging.pattern.level: "%5p [${spring.application.name},%X{traceId},%X{spanId}]"
```
'''),
    dict(topic='microservices', q='Scenario: Two services need the same customer data. Should they share one database?', md='''
No. A shared DB couples their schema, deployments and scaling (a "distributed monolith").

### Options
- The **owner** service exposes an API; others call it (with caching).
- The owner publishes **events** (`CustomerUpdated`); others keep a **local read copy** of just the fields they need.
- For reporting, stream data into a separate analytics store (CDC → warehouse).

> Rule: one service owns writes for a piece of data. Others read through its API or its events.
'''),
    dict(topic='microservices', q='Scenario: You must split a large monolith into microservices without stopping the business. How do you approach it?', md='''
- Find **bounded contexts** (DDD event storming); start with one that changes often and has few dependencies (e.g. notifications, catalog).
- **Strangler fig**: put a gateway/proxy in front; route one feature at a time to the new service; the rest still goes to the monolith.
- Split the **data** too: new service gets its own schema; sync with CDC/events during the transition.
- Add observability, CI/CD and contract tests **before** the first split.
- Keep each step reversible (feature flags, route back).

> Anti-pattern: splitting by technical layer (UI service, DB service) or creating many services that must deploy together.
'''),
    dict(topic='microservices', q='Scenario: How do you roll out a new version with zero downtime and roll back quickly if it misbehaves?', md='''
| Strategy | How | When |
|---|---|---|
| Rolling update | replace pods a few at a time | default in Kubernetes |
| Blue-green | full new stack, switch traffic at once | fast rollback, costs double |
| Canary | 1% → 10% → 100% with metric checks | risky changes |
| Feature flag | code deployed dark, enabled per user | decouple deploy and release |

- Readiness probe must pass before traffic arrives; graceful shutdown (`server.shutdown=graceful`) drains in-flight requests.
- DB changes must be **backward compatible** (expand → migrate → contract) so old and new versions run together.
- Automate rollback on error-rate or latency alarms.
'''),
    dict(topic='microservices', q='Scenario: A Kubernetes pod keeps restarting (CrashLoopBackOff / OOMKilled). How do you debug it?', md='''
- `kubectl describe pod` → last state, exit code, events (OOMKilled = exit 137).
- `kubectl logs <pod> --previous` → error before the crash.
- **OOMKilled**: container memory limit too low for heap + metaspace + threads + direct buffers. Use `-XX:MaxRAMPercentage=75` instead of a fixed `-Xmx` larger than the limit.
- **Liveness probe** too strict (app still starting) → kubelet kills it. Add a `startupProbe` or longer `initialDelaySeconds`.
- Missing config/secret, DB unreachable at startup → fix config, add retry on startup.
'''),
    dict(topic='microservices', q='Scenario: Configuration and secrets differ per environment and must change without rebuilding. How do you manage them?', md='''
- Externalise config: Spring profiles + env vars / ConfigMaps; central config with **Spring Cloud Config** or AWS AppConfig.
- Secrets in **Vault / AWS Secrets Manager / Kubernetes Secrets (encrypted at rest)**, never in Git or the image.
- Refresh at runtime: `@RefreshScope` + `/actuator/refresh` or Spring Cloud Bus; or restart pods via rolling update.
- Rotate secrets regularly; give each service its own credentials with least privilege.
'''),
    dict(topic='microservices', q='Scenario: The API gateway must authenticate users, and internal services must trust the caller. How do you design auth across services?', md='''
- User logs in at the identity provider (Keycloak, Okta, Cognito) → receives a short-lived **JWT access token** (OAuth2/OIDC).
- **Gateway** validates the token (signature, expiry, audience), applies rate limits, forwards the request with the token.
- Each service is also a **resource server**: validates the JWT again and checks scopes/roles (zero trust: do not trust the network).
- Service-to-service calls without a user: **client credentials** grant, or **mTLS** with a service mesh identity.

```java
http.authorizeHttpRequests(a -> a.requestMatchers("/admin/**").hasAuthority("SCOPE_admin")
                                  .anyRequest().authenticated())
    .oauth2ResourceServer(o -> o.jwt(Customizer.withDefaults()));
```
'''),
    dict(topic='microservices', q='Scenario: Service A calls B, which calls C, which calls back A for some data. What is wrong and how do you fix it?', md='''
A **cyclic dependency**: deployments become coupled, latency adds up, and one failure can loop or deadlock.

- Move the shared logic/data to the service that **owns** it.
- Pass the needed data in the original request instead of calling back.
- Replace a synchronous call with an **event** (C publishes, A reacts).
- Draw the dependency graph; services should form a DAG.
'''),
    dict(topic='microservices', q='Scenario: A list page calls 5 services to build its response and is slow. How do you speed it up?', md='''
- Call independent services **in parallel** (`CompletableFuture.allOf` / WebClient `Mono.zip`) instead of one after another.
- **API composition at a BFF/gateway** with timeouts and partial results.
- **CQRS read model**: build a denormalised view from events so one query serves the page.
- Cache data that rarely changes; batch endpoints (`/customers?ids=1,2,3`) instead of N+1 calls.

```java
var user  = CompletableFuture.supplyAsync(() -> userClient.get(id), pool);
var order = CompletableFuture.supplyAsync(() -> orderClient.recent(id), pool);
CompletableFuture.allOf(user, order).orTimeout(800, MILLISECONDS).join();
```
'''),
    dict(topic='microservices', q='Scenario: Traffic spikes 10x during a flash sale. How do you prepare the microservices?', md='''
- **Autoscale** stateless services (HPA on CPU/RPS), pre-scale before the event; check DB connection limits when pods multiply.
- **Queue writes** (orders into Kafka) and process at a steady rate; reply "order received".
- **Cache** catalog/price reads (Redis, CDN).
- **Rate limit** and shed load at the gateway; protect critical paths (checkout) over non-critical (recommendations).
- Load test beforehand; set alarms on p99 latency, error rate and lag.
'''),
    dict(topic='microservices', q='Scenario: How do you version a REST API used by mobile apps you cannot force to update?', md='''
- Prefer **additive, backward-compatible** changes (new optional fields, new endpoints); clients ignore unknown fields.
- Breaking change → new version: URI (`/v2/orders`), header or media type. Run v1 and v2 together.
- Track usage of old versions; announce deprecation (`Deprecation`/`Sunset` headers) and remove only when traffic is near zero.
- Contract tests (Pact) between consumers and providers catch breaking changes in CI.
'''),
    dict(topic='microservices', q='Scenario: Your service gets "too many connections" from the database after scaling to 30 pods. Why and how do you fix it?', md='''
Each pod has a Hikari pool (default 10). 30 pods × 10 = 300 connections > DB `max_connections`.

- Size pools from the DB side: total = pods × pool size must stay under the DB limit with headroom.
- Smaller pools are usually faster (few busy connections beat many idle ones).
- Use a proxy (RDS Proxy, PgBouncer) to multiplex.
- Find slow queries holding connections; set `connectionTimeout` and leak detection.

```yaml
spring.datasource.hikari.maximum-pool-size: 8
spring.datasource.hikari.leak-detection-threshold: 20000
```
'''),
    dict(topic='microservices', q='Scenario: An event-driven order flow sometimes leaves an order stuck in PENDING forever. How do you detect and fix it?', md='''
A message was lost, a consumer failed silently, or a compensation never ran.

- Store saga state with a **timestamp and timeout**; a scheduled job finds sagas past their deadline and retries or compensates.
- Use the **outbox** so events are never lost between DB and broker; DLT + alerts for failed consumers.
- Make every step idempotent so a retry is safe.
- Expose a dashboard/metric "orders pending > 10 min".
'''),
    dict(topic='microservices', q='Scenario: When would you NOT use microservices?', md='''
- Small team (one team can own a modular monolith well).
- Domain not understood yet; boundaries will move.
- No CI/CD, monitoring or container platform in place.
- Strong consistency across most operations.

> A well-structured **modular monolith** (clear modules, own schemas) is a good start; extract services when a module needs independent scaling or deployment.
'''),
    dict(topic='microservices', q='Scenario: Two instances of a scheduled job run at the same time after you scale to 3 pods and send duplicate emails. How do you fix it?', md='''
`@Scheduled` runs in every instance.

- Use a distributed lock: **ShedLock** (DB/Redis lock table) so only one pod runs the job.
- Or run it as a Kubernetes **CronJob** / a single worker.
- Still make the job idempotent (mark rows as sent in the same transaction).

```java
@Scheduled(cron = "0 */5 * * * *")
@SchedulerLock(name = "sendReminders", lockAtMostFor = "4m")
public void sendReminders() { ... }
```
'''),
    dict(topic='microservices', q='Scenario: How do you handle a distributed transaction that updates Order, Payment and Inventory if 2PC is not allowed?', md='''
Use a **Saga**: a sequence of local transactions with **compensating actions**.

| Step | Compensation |
|---|---|
| Order: create PENDING | cancel order |
| Inventory: reserve | release reservation |
| Payment: charge | refund |
| Order: mark CONFIRMED | — |

- **Orchestration** (a saga coordinator, e.g. Temporal/Camunda or your own state machine) for many steps and clear visibility.
- **Choreography** (services react to events) for a few steps.
- Each step publishes via outbox; consumers are idempotent; timeouts trigger compensation.
'''),
]
