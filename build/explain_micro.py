"""Clear explanations for microservices interview questions (attached to matching notes, or added)."""

E = dict
ENTRIES = [

# ---------------------------------------------------------------- basics and boundaries
E(topic='microservices', q='What is a microservice?', aka=['Explain microservices and when you would avoid them.'],
  md='''
A **microservice** is a small, independently **deployable** service that owns **one business capability** (orders, payments, inventory) and **its own data**, and talks to other services over the network (REST/gRPC or events).

**Key characteristics:** single responsibility, its own database, independent deploy and scale, a team owns it end to end, and failures are isolated.

| Monolith | Microservices |
|---|---|
| One deployable, one DB | Many deployables, a DB per service |
| Simple local calls and transactions | Network calls, eventual consistency |
| Scale everything together | Scale only the hot service |
| Easy to start | Needs CI/CD, observability, discovery, gateway |

**When to avoid them:** a small team, an early product with unclear domain boundaries, low scale, or no DevOps maturity. Start with a **modular monolith** and split later.
'''),

E(topic='microservices', q='Are microservices always better than a monolith?',
  md='''
**No.** Microservices trade **code complexity** for **operational complexity**: network failures, distributed transactions, versioning, monitoring and many pipelines.

Choose a **(modular) monolith** when the team is small, the domain is still changing, or scale is modest.
Choose **microservices** when several teams need to deploy independently, parts of the system have very different scaling or availability needs, or the domain boundaries are clear.

> **Interview line:** "Microservices are an organisational scaling tool. I'd start with a well-modularised monolith and extract services where independent deployment or scaling clearly pays off."
'''),

E(topic='microservices', q='What is a distributed monolith?',
  md='''
A system split into services that **cannot change or deploy independently**. You get all the cost of microservices with none of the benefits.

Signs:
- Releasing one feature requires deploying 5 services together.
- Services share one database or tables.
- Long synchronous call chains (A -> B -> C -> D), where one failure breaks everything.
- A shared "common" library holding domain models that every service must upgrade in lock-step.

Fix: redraw boundaries around business capabilities, give each service its own data, prefer async events for cross-service updates, and version APIs.
'''),

E(topic='microservices', q='How small should a microservice be?', aka=['How do you decide service granularity?'],
  md='''
Not "N lines of code". A service should be **small enough for one team to own and change independently, and big enough that most changes stay inside it**.

Good signals that the size is right:
- It maps to one **bounded context** or business capability.
- Most features touch only this service.
- It does not need synchronous calls to others for every request (no chatty APIs).
- It can be rewritten in a few weeks if needed.

Too small (nano-services) leads to chatty calls and distributed transactions everywhere. Too big means several teams step on each other.
'''),

E(topic='microservices', q='What are the main disadvantages?', aka=['What are the disadvantages of microservices?'],
  md='''
- **Network is unreliable:** latency, timeouts and partial failures need retries, timeouts and circuit breakers.
- **Data consistency:** no cross-service ACID transactions, so you need sagas, outbox and eventual consistency.
- **Operational overhead:** many pipelines, deployments, configs and secrets.
- **Observability:** debugging needs distributed tracing, correlation ids and central logs.
- **Testing:** contract and integration tests across services.
- **Versioning:** APIs and events must stay backward compatible.
- **Cost:** more infrastructure and more engineers to run it.
'''),

E(topic='microservices', q='How do you identify microservice boundaries?',
  aka=['How do you choose a service boundary?', 'Decompose by business capability'],
  md='''
1. **Business capabilities:** what the business *does*, such as Ordering, Payments, Inventory, Shipping and Notifications.
2. **DDD bounded contexts:** where a word changes meaning ("Product" in Catalog vs in Inventory), there is a boundary.
3. **Data ownership:** each piece of data has exactly one owning service. Others get it by API or events.
4. **Change together, live together:** things that always change together belong in one service.
5. **Team ownership:** one team per service (Conway's law).
6. **Different non-functional needs:** something that needs much more scale or a different availability level may be split out.

> **Red flag:** if two services must be deployed together or share tables, the boundary is wrong.
'''),

E(topic='microservices', q='What is a bounded context?', aka=['Can one bounded context contain multiple services?'],
  md='''
A **bounded context** (from Domain-Driven Design) is a boundary inside which a model and its words have **one exact meaning**. "Customer" in Billing has a payment method and invoices; "Customer" in Support has tickets. They are different models in different contexts.

- A microservice usually implements **one** bounded context.
- One bounded context **can** be split into several services if it is large (e.g. Catalog search and Catalog admin), but they should be owned by the same team.
- Contexts integrate through published APIs/events and translate between models (an **anti-corruption layer**).
'''),

E(topic='microservices', q='Why is a shared database problematic?',
  md='''
If services share tables, they are **coupled through the schema**:
- One team's column rename breaks another service at runtime.
- You cannot deploy or scale them independently.
- Nobody clearly owns the data, so business rules get duplicated and drift apart.
- One service's heavy query slows the others down.

**Instead:** database per service (a separate schema at minimum). Share data via APIs or events, and keep read-only copies (projections) where another service needs to query it.
'''),

E(topic='microservices', q='What is the Strangler pattern?', aka=['How would you migrate a monolith?', 'Strangler migration flow'],
  md='''
Migrate a monolith **gradually**: put a router/API gateway in front, build new functionality (or extract one capability) as a service, route that traffic to the new service, and repeat until the monolith is empty ("strangled").

```text
Client -> Gateway --/orders/**--> Order Service (new)
                 \\--everything else--> Monolith
```

Steps: pick a low-risk, well-bounded capability first; give it its own data (sync data with CDC/events during the transition); use feature flags to switch traffic and roll back; and delete the old code once traffic is fully moved.
'''),

# ---------------------------------------------------------------- communication
E(topic='microservices', q='Explain the difference between synchronous and asynchronous communication in microservices and discuss scenarios',
  aka=['Explain the difference between synchronous and asynchronous', 'When would you choose asynchronous communication?',
       'Communication decision'],
  md='''
| | Synchronous (REST, gRPC) | Asynchronous (Kafka, RabbitMQ) |
|---|---|---|
| Caller | waits for the response | publishes and continues |
| Coupling | temporal: both must be up | loose: consumer can be down |
| Consistency | immediate answer | eventual |
| Failure impact | cascades up the call chain | buffered in the broker |
| Good for | queries, user needs the answer now (price, stock check, login) | notifications, workflows, updating other services, high load spikes |

**Example:** placing an order calls Payment **synchronously** (the user must know if payment worked), then publishes `OrderPlaced` **asynchronously** for Shipping, Email and Analytics.

> Rule of thumb: synchronous for **queries** that the user waits for, asynchronous for **events** that other services react to.
'''),

E(topic='microservices', q='How does one microservice call another microservice?',
  md='''
**Synchronously** via HTTP (REST) or gRPC, using the **service name** resolved by service discovery (Eureka or Kubernetes DNS) and a client-side or platform load balancer. Or **asynchronously** by publishing an event to Kafka/RabbitMQ.

```java
// Spring Boot 3.2+: declarative HTTP interface (or OpenFeign)
@HttpExchange("/payments")
interface PaymentClient {
    @PostExchange PaymentResponse charge(@RequestBody PaymentRequest req);
}

@Bean PaymentClient paymentClient(RestClient.Builder b) {
    RestClient rc = b.baseUrl("http://payment-service").build();   // name resolved by discovery / k8s DNS
    return HttpServiceProxyFactory.builderFor(RestClientAdapter.create(rc)).build().createClient(PaymentClient.class);
}
```

Always add: **timeouts**, **retry with backoff** (only for idempotent calls), a **circuit breaker** with fallback, propagation of the **trace id and auth token**, and TLS between services.
'''),

E(topic='microservices', q='What is temporal coupling?',
  md='''
**Temporal coupling** means two services must be **up at the same time** for a request to work. With synchronous call chains A -> B -> C, availability multiplies: 99.9% x 99.9% x 99.9% is about 99.7%.

Reduce it with:
- **async messaging** (the broker stores the message until the consumer is back);
- **local copies** of the data you need (built from events), instead of calling at request time;
- **caching** plus timeouts and fallbacks for calls that must stay synchronous.
'''),

E(topic='microservices', q='How do you return a result for a long-running operation?',
  md='''
Don't keep the HTTP request open. Use the **asynchronous request-reply** pattern:

1. `POST /reports`, which returns **202 Accepted** with `Location: /reports/123/status`.
2. The work runs in the background (queue/worker).
3. The client **polls** `GET /reports/123/status` (`PENDING`, `RUNNING`, `DONE` + result URL), or gets a **webhook**, **WebSocket/SSE** push, or an email.

```http
POST /reports            -> 202 Accepted, Location: /reports/123
GET  /reports/123        -> 200 {"status":"RUNNING","progress":40}
GET  /reports/123        -> 303 See Other, Location: /files/report-123.pdf
```
'''),

E(topic='microservices', q='Why not expose JPA entities?', aka=['Why not expose JPA entities in REST APIs?'],
  md='''
- **Couples the API to the DB schema:** renaming a column breaks clients.
- **Leaks data:** internal fields (password hash, audit columns, internal ids).
- **Lazy loading problems:** `LazyInitializationException`, N+1 queries, or infinite recursion in JSON (bidirectional relations).
- **Mass-assignment security risk:** clients can set fields they should not (`role`, `balance`).
- **No API versioning freedom.**

Use **DTOs** (Java `record`s) for requests and responses, map them with MapStruct or by hand, and validate request DTOs with `@Valid`.
'''),

E(topic='microservices', q='How do you avoid chatty services?',
  md='''
**Chatty** means a single user request triggers many small calls between services (N+1 over the network), which adds latency and failure points.

Fixes:
- **Coarser APIs:** `GET /orders/{id}?include=items,payment` or batch endpoints (`/products?ids=1,2,3`).
- **Local read models:** keep the data you need via events (CQRS projection).
- **API composition / BFF** at the edge, with parallel calls (`CompletableFuture`).
- **Caching** of reference data.
- Re-check the boundaries: lots of chatting often means the split is wrong.
'''),

E(topic='microservices', q='What is the difference between a command and an event?',
  md='''
| Command | Event |
|---|---|
| "Do this": `ChargePayment`, `ReserveStock` | "This happened": `PaymentCharged`, `OrderPlaced` |
| Sent to **one** specific receiver | Published to **anyone** interested |
| Can be rejected | A fact in the past; cannot be rejected |
| Imperative name | Past-tense name |
| Used in orchestration | Used in choreography / event-driven designs |

Commands create a dependency on the receiver; events keep the publisher unaware of who reacts.
'''),

E(topic='microservices', q='How do you maintain backward compatibility?',
  aka=['How do you prevent schema coupling?', 'Compatibility rules'],
  md='''
**APIs**
- Only **add**: new optional fields and endpoints. Never remove, rename or change the type of a field.
- Clients ignore unknown fields (tolerant reader).
- For breaking changes, **version** the API (`/v2/orders` or a header) and run both until clients migrate.
- **Consumer-driven contract tests** (Spring Cloud Contract, Pact) catch breaks in CI.

**Events** follow the same rules, plus a **Schema Registry** with compatibility checks.

**Database:** use expand-and-contract migrations (add column, backfill, switch code, remove the old column later).
'''),

# ---------------------------------------------------------------- gateway and discovery
E(topic='microservices', q='What is an API Gateway?',
  aka=['What is API Gateway and why do we need it?', 'Why do we need it?', 'API gateway responsibilities',
       'Explain the concept of API Gateway in the context of microservices, and discuss its key responsibilities and benefits.'],
  md='''
An **API Gateway** is the **single entry point** for all clients. It routes each request to the right microservice and handles cross-cutting concerns in one place.

**Responsibilities**
- **Routing:** `/orders/**` to order-service, `/payments/**` to payment-service.
- **Authentication:** validate the JWT/OAuth2 token once at the edge.
- **Rate limiting** and throttling per client or API key.
- **Load balancing**, retries, timeouts and circuit breaking.
- **SSL termination**, CORS, request/response transformation.
- **Aggregation / BFF:** one call that combines several services for a mobile screen.
- **Observability:** access logs, metrics and adding a correlation/trace id.

```yaml
spring:
  cloud:
    gateway:
      routes:
        - id: orders
          uri: lb://order-service
          predicates: [ Path=/api/orders/** ]
          filters:
            - StripPrefix=1
            - name: RequestRateLimiter
              args: { redis-rate-limiter.replenishRate: 100, redis-rate-limiter.burstCapacity: 200 }
```

**Tools:** Spring Cloud Gateway, Kong, NGINX, AWS API Gateway, Apigee.
**Without it:** clients would need every service's address, and each service would re-implement auth and rate limits.
'''),

E(topic='microservices', q='Is an API Gateway a single point of failure?',
  md='''
It **can be** if you run a single instance. In practice:
- Run **multiple instances** behind a load balancer, across availability zones.
- Keep it **stateless** (rate-limit counters in Redis, tokens validated by signature).
- Keep business logic **out** of it, so it is simple and fast.
- Autoscale it and monitor its latency and error rate.
- Use managed gateways (AWS API Gateway) that are highly available by design.
'''),

E(topic='microservices', q='What is Service Discovery?',
  aka=['What is Service Discovery pattern?', 'How do microservices discover each other?',
       'Service discovery registration and complete call flow', 'Service discovery options',
       'Discuss the concept of service discovery and its role in a microservices architecture. Explain how service discovery is typically implemented, and provide examples of tools used for service discovery.'],
  md='''
Service instances start, stop and move (autoscaling, containers), so their IPs keep changing. **Service discovery** lets a service find healthy instances of another service **by name**.

**How it works**
1. **Register:** each instance registers its name and address with a **registry** on startup.
2. **Heartbeat:** it renews regularly; instances that stop sending heartbeats are removed.
3. **Lookup:** the caller asks for `payment-service` and gets a list of healthy instances.
4. **Load balance:** pick one instance (round robin, etc.) and call it.

| Type | Who looks up | Example |
|---|---|---|
| Client-side | The calling service (with Spring Cloud LoadBalancer) | Netflix **Eureka**, Consul |
| Server-side | A load balancer or router | **Kubernetes Service** (DNS + kube-proxy), AWS ALB |

```java
@Bean @LoadBalanced
RestClient.Builder lbClient() { return RestClient.builder(); }
// http://payment-service/api/pay -> resolved to a healthy instance
```

**Tools:** Eureka, Consul, Zookeeper, etcd, Kubernetes DNS.
'''),

E(topic='microservices', q='Do we need Eureka in Kubernetes?', aka=['How does service discovery work in Kubernetes?'],
  md='''
**Usually no.** Kubernetes already provides discovery:
- A **Service** gets a stable DNS name (`payment-service.default.svc.cluster.local`) and a virtual IP.
- **kube-proxy** load-balances across the **ready** pods (readiness probes decide which ones).
- Pods register and deregister automatically as they start, stop or fail.

So you just call `http://payment-service:8080`. Eureka is still useful when services run **outside** Kubernetes too (VMs plus k8s), or when you need client-side load balancing features. A **service mesh** (Istio, Linkerd) adds mTLS, retries and traffic shifting on top.
'''),

E(topic='microservices', q='What is a service mesh?',
  md='''
A **service mesh** (Istio, Linkerd, Consul Connect) puts a **sidecar proxy** (e.g. Envoy) next to every service instance. All traffic between services flows through these proxies, and a control plane configures them.

It provides, **without code changes**: mTLS encryption and service identity, retries, timeouts and circuit breaking, traffic splitting (canary, A/B), and metrics and tracing for every call.

Trade-off: more moving parts, added latency of a few milliseconds per hop, and the operational learning curve. Worth it when you have many services and polyglot stacks.
'''),

# ---------------------------------------------------------------- data, transactions, saga
E(topic='microservices', q='What is Saga Design Pattern?',
  aka=['What is a Saga?', 'Saga fund transfer flow and partial failures', 'When would I choose Saga?', 'When would you choose Saga?'],
  md='''
A **Saga** manages a business transaction that spans several services **without** a distributed lock. It is a sequence of **local transactions**; if one step fails, the saga runs **compensating transactions** to undo the earlier steps.

**Example: place an order**
1. Order service: create order (`PENDING`).
2. Payment service: charge the card.
3. Inventory service: reserve stock. **Fails (out of stock).**
4. Compensate: Payment refunds; Order is marked `CANCELLED`.

| Choreography | Orchestration |
|---|---|
| Each service reacts to events and emits the next | A central **orchestrator** tells each service what to do |
| No central brain, loose coupling | Flow is in one place, easy to see and change |
| Hard to follow with many steps | The orchestrator is extra code to run |
| Good for 2-4 steps | Good for complex flows (Temporal, Camunda, a state machine) |

**Choose a saga when** a business process spans services that own their own data and you can accept **eventual consistency**. Use the **outbox** to publish saga events reliably, and make every step **idempotent**.
'''),

E(topic='microservices', q='Is Saga strongly consistent?',
  md='''
**No.** A saga is **eventually consistent**. Between steps, other requests can see intermediate states (order `PENDING`, payment taken but stock not yet reserved). There is no isolation (it is ACD, not ACID).

Handle it with semantic locks (status `PENDING` blocks other changes), designing the UI around pending states, and ordering steps so the riskiest or most reversible ones run first.
'''),

E(topic='microservices', q='Is compensation the same as rollback?', aka=['Is compensation always the exact inverse?'],
  md='''
**No.** A rollback undoes uncommitted work invisibly. A **compensation** is a **new business transaction** that semantically undoes an already-committed one, and the effects may already have been seen.

- Charging a card is compensated with a **refund** (a new record), not by deleting the charge.
- A sent email **cannot** be unsent; the compensation is a "sorry, order cancelled" email.
- Compensation may not be an exact inverse: a refund may carry fees, or a released seat may already be resold.

So design compensations explicitly, make them idempotent and retryable, and log them for audit.
'''),

E(topic='microservices', q='How do you track a Saga across services?', aka=['How do you track a Saga?'],
  md='''
- Give every saga a **saga id / correlation id** carried in every command, event and log line.
- **Orchestration:** the orchestrator persists the saga **state machine** (`STARTED -> PAYMENT_DONE -> STOCK_RESERVED -> COMPLETED / COMPENSATING`) in its DB.
- **Choreography:** each service stores its step status; a tracking service or **distributed tracing** (OpenTelemetry, Jaeger, Zipkin) reconstructs the flow.
- Add **timeouts** to detect stuck sagas, and a dashboard or alert for sagas stuck in a non-final state.
'''),

E(topic='microservices', q='When should you not use a Saga?',
  md='''
- When the data can live in **one service and one database**: just use a local ACID transaction (often the boundary is wrong).
- When the business needs **strict, immediate consistency** and isolation (e.g. a core banking ledger posting); keep it in one service.
- When there is only one step, or the steps cannot be compensated and cannot be reordered to fail safely.
- When a simple **outbox + idempotent consumer** is enough (one update followed by notifications).
'''),

E(topic='microservices', q='What happens if a compensating transaction fails?',
  md='''
A compensation **must eventually succeed**, so treat it like any critical message:
1. **Retry** with backoff (the compensation must be idempotent).
2. Persist the saga state so a crash resumes the compensation.
3. After N attempts, move it to a **DLQ / manual intervention queue** and **alert** operations.
4. Provide tooling to fix and re-drive it, and keep an audit trail.

Design compensations to be simple and unlikely to fail (e.g. release a reservation rather than calling a fragile external system).
'''),

E(topic='microservices', q='What isolation problems can occur in a Saga?',
  md='''
Because each step commits independently, sagas lack isolation:
- **Dirty reads:** another saga reads data that will be compensated later (it sees a reservation that gets cancelled).
- **Lost updates:** two sagas overwrite each other's changes.
- **Non-repeatable reads:** data changes between two steps of the same saga.

**Countermeasures:** a semantic lock (status `PENDING`), commutative updates (increment/decrement instead of set), version numbers (optimistic locking), re-reading values before acting, and ordering steps so the pivot (point of no return) comes last.
'''),

E(topic='microservices', q='Saga or two-phase commit?',
  aka=['Distributed transactions and two phase commit', 'Why not use a distributed transaction everywhere?',
       'How do you handle distributed transactions?', 'Which approach is better?', 'Which approach would I choose?'],
  md='''
| | Two-phase commit (2PC / XA) | Saga |
|---|---|---|
| Consistency | Strong, atomic | Eventual |
| How | A coordinator asks all participants to *prepare*, then *commit* | Local transactions + compensations |
| Locks | Held across services until commit | None across services |
| Availability | Coordinator or one participant down blocks everyone | Each service works independently |
| Support | Needs XA-capable resources; Kafka and most NoSQL stores do not support it | Works with any DB/broker |

**Why not 2PC everywhere:** it blocks on failures, holds locks during network round-trips (poor throughput), couples availability, and most modern infrastructure does not support it.

> **Answer:** in microservices prefer **Saga + Outbox + idempotent consumers**. Use 2PC only inside one system that supports it (two databases in a monolith), or avoid the need by putting the data in one service.
'''),

E(topic='microservices', q='What is eventual consistency?', aka=['How do you explain eventual consistency to the business?'],
  md='''
**Eventual consistency:** after an update, different services may show different values for a **short time**, but if no new updates happen, they all **converge** to the same value.

Example: you place an order; the order page shows "Confirmed" immediately, while the "My rewards points" screen updates a second later when it processes the `OrderPlaced` event.

**Explaining it to the business:** "Like a bank transfer: you see 'processing' for a moment before it is final. In exchange, one slow system never blocks the checkout." Agree on how long the delay is allowed to be (seconds, not hours) and show **pending** states in the UI.
'''),

E(topic='microservices', q='What is the transactional outbox pattern?', aka=['How does the outbox work?', 'Transactional Outbox', 'Transactional outbox flow', 'Outbox relay'],
  md='''
The **outbox** solves the dual-write problem (update the DB **and** publish an event reliably).

1. In **one local DB transaction**, save the business change **and** an event row in an `outbox` table.
2. A **relay** reads new outbox rows and publishes them to Kafka/RabbitMQ:
   - **Polling publisher:** `SELECT ... WHERE status='NEW' ORDER BY id FOR UPDATE SKIP LOCKED`.
   - **CDC (Debezium):** reads the DB transaction log and streams outbox inserts to Kafka.
3. Mark the rows as sent (or delete them).

```sql
CREATE TABLE outbox (
  id UUID PRIMARY KEY, aggregate_type TEXT, aggregate_id TEXT,
  event_type TEXT, payload JSONB, created_at TIMESTAMP, status TEXT);
```

The result is **at-least-once** publishing, so consumers must be idempotent (dedupe on the event id).
'''),

E(topic='microservices', q='What fields should an outbox contain?',
  md='''
| Field | Why |
|---|---|
| `id` (UUID) | The **event id** consumers use to dedupe |
| `aggregate_type`, `aggregate_id` | Topic routing; the aggregate id becomes the **Kafka key** (keeps ordering per entity) |
| `event_type` | e.g. `OrderPlaced`, for consumers to route |
| `payload` (JSON) | Event data |
| `created_at` | Ordering and monitoring of relay delay |
| `status` / `published_at` | Polling relay bookkeeping (not needed with CDC) |
| `trace_id` / headers | Keeps distributed tracing across the async hop |
| `version` (optional) | Schema version of the payload |
'''),

E(topic='microservices', q='Outbox vs Saga?',
  md='''
They are **not alternatives**; they solve different problems and are used together.
- **Outbox:** a **reliability technique** for one service: "my DB change and my event are published together."
- **Saga:** a **workflow pattern** across services: "a multi-step business transaction with compensations."

Each step of a saga typically uses an **outbox** to emit its event or command reliably.
'''),

E(topic='microservices', q='Should an event be published inside the database transaction?',
  aka=['Scenario: An event repeatedly fails to publish.'],
  md='''
**Not directly to the broker.** If you call `kafka.send()` inside `@Transactional`:
- the send may succeed and the DB transaction then rolls back (a phantom event); or
- the DB commits and the send fails (a lost event);
- and a slow broker holds your DB transaction and locks open.

**Do instead:** write the event to an **outbox table inside** the transaction, and publish **after commit** with a relay (or at minimum `@TransactionalEventListener(phase = AFTER_COMMIT)`, which can still lose events if the app crashes).

If an outbox event **repeatedly fails** to publish: keep retrying with backoff (do not drop it), alert on outbox age or size, check the broker, topic and ACLs and serialization, and for a truly bad payload move it to a parked/failed status for manual handling, so it does not block later events for other keys.
'''),

E(topic='microservices', q='How do you maintain data consistency between microservices?',
  md='''
Each service owns its data, so there are no cross-service ACID transactions. Use:
1. **Saga** (choreography or orchestration) for multi-step business transactions, with compensations.
2. **Transactional outbox** so a state change and its event are never out of sync.
3. **Idempotent consumers** (dedupe by event id), because delivery is at-least-once.
4. **Event-carried state transfer / CQRS read models** so other services keep the copies they need.
5. **Optimistic locking / versioning** for concurrent updates.
6. **Reconciliation jobs** that compare systems and fix drift (essential for payments).
'''),

E(topic='microservices', q='What is CQRS?', aka=['CQRS versus Event Sourcing?', 'CQRS and Event Sourcing'],
  md='''
**CQRS (Command Query Responsibility Segregation):** use **separate models** for writes (commands) and reads (queries). Writes go to a normalized model with business rules; events update one or more **read models** optimized for queries (denormalized tables, Elasticsearch, Redis).

**Event Sourcing:** store the **sequence of events** (`Deposited 100`, `Withdrawn 30`) as the source of truth, instead of the current state. The state is rebuilt by replaying events.

| | CQRS | Event Sourcing |
|---|---|---|
| Idea | Split read and write models | Store events instead of state |
| Needs the other? | No | Usually paired with CQRS for queries |
| Benefit | Fast, scalable queries | Full audit history, replay, time travel |
| Cost | Eventual consistency of read models | Complexity, event versioning, snapshots |

Use them for complex domains or heavy read loads (dashboards, search, audit-heavy finance), not for simple CRUD.
'''),

E(topic='microservices', q='How do you handle concurrent inventory updates?', aka=['How do you prevent overselling?'],
  md='''
Never do "read stock, then check, then write" without protection. Options:

1. **Atomic conditional update** (simplest and fastest):
```sql
UPDATE inventory SET available = available - :qty
WHERE sku = :sku AND available >= :qty;     -- 0 rows updated means out of stock
```
2. **Optimistic locking:** a `@Version` column; on conflict, retry.
3. **Pessimistic lock:** `SELECT ... FOR UPDATE` (fine at low contention).
4. **Redis** `DECRBY` / a Lua script for very hot items (flash sales), with reconciliation to the DB.
5. **Reservation with expiry:** reserve at checkout and release if not paid within 15 minutes.

Make the reservation call **idempotent** (by order id), so retries do not reserve twice.
'''),

E(topic='microservices', q='How do you choose a database for a service?',
  md='''
Choose per service, based on its access patterns:
| Need | Choice |
|---|---|
| Transactions, relations, money | PostgreSQL / MySQL |
| Huge scale key-value, predictable access | DynamoDB / Cassandra |
| Flexible documents | MongoDB |
| Caching, counters, rate limits | Redis |
| Full-text search, filtering | Elasticsearch / OpenSearch |
| Relationships (graph) | Neo4j |
| Time series metrics | TimescaleDB / InfluxDB |

Also weigh the team's skills, managed-service availability, backup/restore needs and cost. Polyglot persistence is allowed, but don't add a new database type without a clear need.
'''),

E(topic='microservices', q='What is the CAP theorem?', aka=['What is the PACELC extension?'],
  md='''
**CAP:** during a network **partition (P)**, a distributed system must choose between **Consistency (C)**, where every read sees the latest write, and **Availability (A)**, where every request gets a response. Partitions will happen, so the real choice is **CP or AP** while partitioned.

- **CP:** HBase, ZooKeeper, etcd, a single-leader SQL DB with synchronous replicas. These refuse requests rather than return stale data.
- **AP:** Cassandra, DynamoDB (default), CouchDB. These answer, possibly with stale data, and reconcile later.

**PACELC** adds: if there is a Partition, choose A or C; **E**lse (normal operation), choose **L**atency or **C**onsistency. Example: DynamoDB is PA/EL (fast by default, strongly consistent reads optional).
'''),

# ---------------------------------------------------------------- resilience
E(topic='microservices', q='What is Circuit Breaker?',
  aka=['Circuit breaker states and implementation',
       'Explain the concepts of circuit breakers and fallback mechanisms in microservices architectures. How do they contribute to system resilience, and what are the considerations when implementing them?'],
  anim='circuitbreaker',
  md='''
A **circuit breaker** stops calling a service that is failing, so the caller **fails fast** instead of waiting on timeouts and running out of threads (a cascading failure).

| State | Behaviour |
|---|---|
| **CLOSED** | Calls pass through; failures are counted in a sliding window |
| **OPEN** | Failure rate exceeded the threshold, so calls are rejected immediately and the **fallback** runs |
| **HALF_OPEN** | After a wait, a few trial calls pass. Success goes to CLOSED; failure goes back to OPEN |

```java
@CircuitBreaker(name = "payment", fallbackMethod = "paymentFallback")
public PaymentResponse pay(PaymentRequest r) { return paymentClient.charge(r); }

private PaymentResponse paymentFallback(PaymentRequest r, Throwable ex) {
    return PaymentResponse.pending(r.orderId());      // queue it, retry later
}
```
```yaml
resilience4j.circuitbreaker.instances.payment:
  sliding-window-size: 20
  minimum-number-of-calls: 10
  failure-rate-threshold: 50
  slow-call-duration-threshold: 2s
  wait-duration-in-open-state: 30s
  permitted-number-of-calls-in-half-open-state: 3
```

**Fallback ideas:** cached data, a default value, a "pending" status plus async processing, or a friendly error. **Considerations:** pick thresholds from real traffic, combine with timeouts, count only relevant exceptions (not 4xx client errors), and monitor the state changes.
'''),

E(topic='microservices', q='How do you handle one microservice being down?',
  aka=['How do you avoid cascading failure?', 'Preventing cascading failures'],
  md='''
Layered defences so one failure does not take everything down:
1. **Timeouts** on every remote call (never wait forever).
2. **Retry with exponential backoff + jitter**, only for idempotent calls and only a few times.
3. **Circuit breaker**: fail fast when the dependency is clearly down.
4. **Fallback**: cached or default data, or degrade the feature ("recommendations unavailable").
5. **Bulkhead**: separate thread pools/connection limits per dependency, so one slow service cannot use up all threads.
6. **Async messaging** for non-urgent work: the queue buffers until the service recovers.
7. **Health checks + autoscaling/restarts** (Kubernetes liveness/readiness).
8. **Rate limiting / load shedding** to protect the struggling service.
'''),

E(topic='microservices', q='Retry versus circuit breaker?',
  md='''
| Retry | Circuit breaker |
|---|---|
| For **transient** failures (a blip, a timeout) | For **sustained** failures (service down or overloaded) |
| Tries the call again | Stops calling for a while |
| Too many retries **add load** to a sick service | Protects both caller and callee |

**Use both:** `Retry( CircuitBreaker( call ) )` in Resilience4j's default aspect order (Retry wraps CircuitBreaker). Retries happen while the circuit is closed; when it opens, calls fail immediately with `CallNotPermittedException`. Configure retry to **not** retry that exception.
'''),

E(topic='microservices', q='What is a retry storm?', aka=['What is the thundering-herd problem?'],
  md='''
**Retry storm:** a service slows down, every client retries (often at several layers: gateway x service x client library), and the traffic multiplies (3 retries over 3 layers is up to 27x), so the struggling service never recovers.

**Thundering herd:** many clients wake up or retry **at the same instant** (a cache entry expires, a service comes back), all hitting the backend together.

**Prevention**
- Retry at **one** layer only, with a small max (2-3).
- **Exponential backoff + jitter** (random delay) to spread retries out.
- **Circuit breakers** and **retry budgets** (e.g. retries at most 10% of traffic).
- For caches: **request coalescing** (one request rebuilds, others wait), staggered TTLs, and serving stale data while refreshing.
'''),

E(topic='microservices', q='What is a bulkhead?',
  md='''
Named after ship compartments: **isolate resources per dependency**, so one failing part cannot sink the whole service.

Example: the order service calls Payment (slow today) and Inventory. Without a bulkhead, all 200 Tomcat threads end up waiting on Payment, so inventory calls and health checks also fail. With a bulkhead of max **20 concurrent** calls to Payment, the extra calls are rejected or queued while the other features keep working.

```yaml
resilience4j.bulkhead.instances.payment:
  max-concurrent-calls: 20
  max-wait-duration: 50ms
# or ThreadPoolBulkhead for a dedicated pool
```
'''),

E(topic='microservices', q='Should every error be retried?',
  md='''
**No.** Retry only **transient** errors on **idempotent** operations.

| Retry | Don't retry |
|---|---|
| Timeouts, connection reset | 400 Bad Request, validation errors |
| 503 Service Unavailable, 429 (respect `Retry-After`) | 401/403 auth errors, 404 |
| DB deadlock or lock timeout | Business rule failures (insufficient funds) |
| Leader election / broker not available | Deserialization / poison messages |

Non-idempotent calls (charging a card) need an **idempotency key** before they can be retried safely.
'''),

E(topic='microservices', q='What is backpressure?',
  md='''
**Backpressure** is a way for a slow consumer to tell a fast producer **"slow down"** instead of being overwhelmed (running out of memory, or growing queues forever).

Examples:
- **Reactive Streams** (WebFlux/Reactor): the subscriber `request(n)`s only as many items as it can handle.
- **Kafka:** the consumer *pulls* at its own pace, and lag grows in the durable log instead of in memory.
- **Bounded queues:** `ArrayBlockingQueue` blocks or rejects when full; a `ThreadPoolExecutor` with `CallerRunsPolicy` slows the submitter.
- **HTTP:** return **429/503** with `Retry-After` (load shedding).
'''),

E(topic='microservices', q='How do you retry a failed transaction?', aka=['How do you retry a failed transaction safely?'],
  md='''
1. Retry only **transient** failures (deadlock, lock timeout, connection blip, optimistic lock conflict).
2. Retry the **whole transaction** in a new transaction, not half of it (`@Retryable` **outside** `@Transactional`).
3. Use **exponential backoff + jitter**, with a max of 3-5 attempts.
4. Make it **idempotent**: an idempotency key or unique constraint, so a retry after an unknown outcome doesn't double-apply.
5. After the final failure: mark it `FAILED`, put it in a DLQ or retry table, alert, and let reconciliation fix it.

```java
@Retryable(retryFor = {CannotAcquireLockException.class, ObjectOptimisticLockingFailureException.class},
           maxAttempts = 3, backoff = @Backoff(delay = 100, multiplier = 2, random = true))
public void transfer(TransferCmd c) { txService.doTransfer(c); }   // doTransfer is @Transactional
```
'''),

# ---------------------------------------------------------------- security
E(topic='microservices', q='What are common microservices vulnerabilities?', aka=['Common threats', 'Securing more than one hundred microservices'],
  md='''
| Risk | Mitigation |
|---|---|
| Broken authentication / weak JWT validation | OAuth2/OIDC, validate signature, `exp`, `aud` and `iss` in every service |
| Broken object-level authorization (IDOR) | Check that the resource belongs to the caller, not just "logged in" |
| Unencrypted service-to-service traffic | **mTLS** (service mesh), TLS everywhere |
| Secrets in code or env files | Vault / AWS Secrets Manager, rotation |
| Over-exposed internal services | Network policies, private subnets, only the gateway is public |
| Injection (SQL, log) | Parameterized queries, input validation |
| Vulnerable dependencies and images | SCA scanning (Dependabot, Snyk), minimal base images |
| Missing rate limits | Gateway rate limiting, quotas |
| Sensitive data in logs | Masking, structured logs without PII |
'''),

E(topic='microservices', q='Why use mTLS?', aka=['What is zero trust?'],
  md='''
**mTLS (mutual TLS):** both client **and** server present certificates. Every service-to-service call is then **encrypted** and **both sides are authenticated**: payment-service knows the caller really is order-service, not a compromised pod.

**Zero trust:** never trust a request just because it comes from "inside" the network. Every call is authenticated (mTLS for the service identity, JWT for the user identity), authorized (least privilege), encrypted, and logged.

A service mesh (Istio/Linkerd) automates mTLS: it issues and rotates certificates with no code changes.
'''),

# ---------------------------------------------------------------- observability and operations
E(topic='microservices', q='What is a health check?', aka=['Explain graceful shutdown and Kubernetes probes.'],
  md='''
An endpoint that reports whether an instance can do its job (Spring Boot Actuator: `/actuator/health`).

| Probe | Question | On failure |
|---|---|---|
| **Liveness** | Is the process stuck/dead? | Kubernetes **restarts** the container |
| **Readiness** | Can it take traffic now (DB reachable, warmed up)? | Removed from the Service endpoints (no traffic) |
| **Startup** | Has a slow app finished starting? | Liveness is held off until it passes |

```yaml
management.endpoint.health.probes.enabled: true    # /actuator/health/liveness and /readiness
server.shutdown: graceful                          # finish in-flight requests
spring.lifecycle.timeout-per-shutdown-phase: 30s
```
Don't put external dependencies in the **liveness** check (a DB outage would restart every pod). **Graceful shutdown:** on SIGTERM, readiness goes DOWN, the pod stops getting new traffic, in-flight requests finish, then the process exits (use a `preStop` sleep of a few seconds).
'''),

E(topic='microservices', q='How do you debug a slow request across services?',
  aka=['Describe your observability and incident-response design.', 'How do you troubleshoot intermittent timeouts?', 'Three pillars'],
  md='''
Use the **three pillars of observability**:
- **Traces** (OpenTelemetry -> Jaeger/Tempo/Zipkin): one **trace id** follows the request through every service. The waterfall shows which span is slow (DB query? remote call? waiting for a connection?).
- **Metrics** (Micrometer -> Prometheus/Grafana): latency p95/p99, error rate, throughput, saturation (thread pools, DB connection pool, CPU, GC).
- **Logs** (structured JSON -> ELK/Loki) with the **trace id** in every line, to jump from a slow span to its logs.

**Intermittent timeouts checklist:** connection pool exhaustion, GC pauses, a noisy neighbour or CPU throttling, retry storms, slow DNS, a single slow pod, lock contention in the DB, and timeouts set shorter than downstream p99.
'''),

E(topic='microservices', q='What is p99 latency?', aka=['What is an SLO?'],
  md='''
**p99 latency:** 99% of requests are faster than this value; 1% are slower. Averages hide outliers, and with fan-out (one page calls 10 services) users hit the slow tail often, so we track **p95/p99**.

- **SLI** (indicator): the measured value, e.g. "% of requests faster than 300 ms".
- **SLO** (objective): the internal target, e.g. "99.9% of checkout requests succeed under 300 ms over 30 days".
- **SLA** (agreement): the contract with customers, with penalties. It is looser than the SLO.
- **Error budget:** 100% - SLO (0.1%). If it is used up, freeze risky releases and focus on reliability.
'''),

E(topic='microservices', q='Why are structured logs useful?', aka=['Structured logging'],
  md='''
**Structured logs** are JSON key-value records instead of free text:
```json
{"ts":"2026-05-01T10:15:30Z","level":"ERROR","service":"payment","traceId":"4bf92f...","orderId":"O-123","msg":"charge failed","code":"CARD_DECLINED"}
```
- Searchable and filterable: `service=payment AND code=CARD_DECLINED`.
- The **traceId** links logs across services.
- Dashboards and alerts on fields, not fragile regexes.
- Consistent fields across teams.

Spring Boot 3.4+: `logging.structured.format.console=ecs`. Never log secrets or full card numbers.
'''),

E(topic='microservices', q='How do you find a performance bottleneck?', aka=['Why can adding pods make the database slower?'],
  md='''
1. **Measure first:** traces show which span is slow; metrics show saturation (CPU, memory, GC, thread pool, DB pool, disk, network).
2. Check the **database**: slow query log, `EXPLAIN`, missing indexes, N+1 queries, lock waits.
3. Check **pools**: connection or thread pool waiting time.
4. **Profile** the JVM (async-profiler, JFR) for CPU hotspots and allocations.
5. Load test (Gatling/k6) to reproduce, change one thing, and measure again.

**Why more pods can slow the DB:** each pod opens its own connection pool. 50 pods x 20 connections = 1,000 connections, which is more than the DB can handle efficiently (context switching, memory, lock contention). The DB is the shared bottleneck. Fix it with smaller pools, PgBouncer/RDS Proxy, read replicas, caching and better queries.
'''),

E(topic='microservices', q='How do you handle a cache stampede?', aka=['Cache hazards'],
  md='''
**Cache stampede:** a hot key expires and thousands of requests miss at once, all hitting the DB together.

Fixes:
- **Request coalescing / lock:** only one request rebuilds (`SETNX lock`), and the others wait or get the stale value.
- **Stale-while-revalidate:** serve the old value and refresh it in the background.
- **Early (probabilistic) refresh** before expiry.
- **TTL jitter:** random TTLs so keys don't all expire together.
- Pre-warm hot keys after deploys.

Related hazards: **cache penetration** (keys that don't exist; cache the null result, or use a Bloom filter) and **cache avalanche** (many keys expire together, or the cache cluster goes down; use jitter, replicas and circuit breakers).
'''),

E(topic='microservices', q='How do you deploy microservices in production?',
  aka=['How do you scale services automatically?', 'Release strategies', 'What should trigger rollback?', 'How do feature flags help?', 'How do you handle feature flags safely?'],
  md='''
**Pipeline:** commit -> CI build + tests -> container image (scanned) -> push to registry -> deploy to Kubernetes (Helm/ArgoCD, GitOps) -> smoke tests -> promote.

| Strategy | How | Rollback |
|---|---|---|
| Rolling | Replace pods gradually | Roll back the Deployment |
| Blue-green | Two environments; switch the router | Switch back instantly |
| Canary | 5% -> 25% -> 100% while watching metrics | Stop the canary |
| Feature flags | Code deployed but switched off; enable per user/percentage | Turn the flag off (no redeploy) |

**Autoscaling:** a Kubernetes **HPA** on CPU, memory or custom metrics (requests per second, Kafka lag with KEDA), plus a cluster autoscaler for nodes.

**Roll back automatically when** error rate, p99 latency or saturation exceed the SLO thresholds during a canary, or health checks fail. **Feature-flag hygiene:** default to off, have an owner and an expiry date, remove old flags, and test both paths.
'''),

E(topic='microservices', q='Why define resource requests?',
  md='''
In Kubernetes:
- **requests** = what the scheduler **reserves** for the pod (it is placed only on a node with that much free). They also drive HPA percentages.
- **limits** = the maximum: CPU above the limit is **throttled**; memory above the limit means the pod is **OOMKilled**.

Without requests, pods get packed onto nodes that cannot actually serve them, and noisy neighbours starve each other. For the JVM, set `-XX:MaxRAMPercentage=75` so the heap fits inside the memory limit, and be careful with tight CPU limits (throttling causes latency spikes).
'''),

E(topic='microservices', q='How do you deploy a breaking database change?', aka=['Database migration rules'],
  md='''
Use **expand and contract** (parallel change), so old and new app versions both work during a rolling deploy:

1. **Expand:** add the new column/table (nullable, no rename or drop). Deploy.
2. **Migrate:** the app writes to **both** old and new; backfill old rows in batches.
3. **Switch reads** to the new column. Deploy.
4. **Contract:** stop writing the old column; drop it in a later release.

Run migrations with Flyway/Liquibase, make them backward compatible, avoid long table locks (batch updates, online DDL), and always have a tested rollback plan.
'''),

E(topic='microservices', q='How do you handle multi-region deployment?', aka=['What is RTO and RPO?'],
  md='''
- **RTO (Recovery Time Objective):** how long you can be down (e.g. 15 min).
- **RPO (Recovery Point Objective):** how much data you can lose (e.g. 1 min of writes).

| Setup | RTO/RPO | Cost |
|---|---|---|
| Backup & restore | Hours | Low |
| Pilot light / warm standby | Minutes | Medium |
| Active-passive (async replication) | Minutes / seconds of data | Medium-high |
| Active-active | ~0 / ~0 | Highest; needs conflict handling |

Multi-region concerns: global DNS routing (Route 53 latency/failover), data replication (Aurora Global, DynamoDB Global Tables), where a user's data must live (regulation), idempotency and conflict resolution for writes in two regions, and **practising failover** regularly.
'''),

# ---------------------------------------------------------------- testing
E(topic='microservices', q='Why not test everything end to end?', aka=['Test layers'],
  md='''
End-to-end tests are **slow, flaky and expensive**, and when they fail it is hard to tell which service broke. Use the **test pyramid**:
- Many **unit tests** (domain logic, fast).
- **Integration tests** per service with real dependencies in **Testcontainers** (DB, Kafka, Redis).
- **Contract tests** between services (Spring Cloud Contract, Pact).
- A **few** end-to-end smoke tests for critical journeys (place order, pay).
- Plus production monitoring and canary releases as the final safety net.
'''),

E(topic='microservices', q='What does Testcontainers provide?',
  md='''
**Testcontainers** starts **real** dependencies (PostgreSQL, Kafka, Redis, LocalStack) in Docker for your tests, and throws them away afterwards. Tests run against the same engine as production instead of H2 or mocks.

```java
@SpringBootTest
@Testcontainers
class OrderRepositoryIT {
    @Container @ServiceConnection
    static PostgreSQLContainer<?> db = new PostgreSQLContainer<>("postgres:16");

    @Container @ServiceConnection
    static KafkaContainer kafka = new KafkaContainer(DockerImageName.parse("apache/kafka:3.8.0"));

    @Test void savesOrder() { ... }
}
```
`@ServiceConnection` (Spring Boot 3.1+) wires the container URLs into the app automatically.
'''),

E(topic='microservices', q='What is consumer-driven contract testing?', aka=['Contract testing'],
  md='''
The **consumer** of an API writes down exactly what it needs from the provider (request plus the expected response fields) as a **contract**. The **provider's** build verifies it still satisfies every consumer's contract.

- It catches breaking changes **before deployment**, without spinning up all the services.
- Tools: **Pact** (consumer-first, with a broker) and **Spring Cloud Contract** (it also generates stubs for consumers to test against).
- It works for messages/events too.
'''),

E(topic='microservices', q='How would you test a Saga?',
  aka=['How do you test an event-driven flow?', 'How do you test eventual consistency without flaky sleeps?'],
  md='''
- **Unit-test** each step and each **compensation** (including idempotency: the same event twice gives the same result).
- **Orchestrator:** test the state machine transitions: success path, failure at each step, timeouts.
- **Integration:** Testcontainers Kafka + DB; publish an event and assert on the resulting state.
- **Failure injection:** make the payment stub fail and assert the order becomes `CANCELLED` and stock is released.

**No `Thread.sleep`.** Poll until the condition is true, with a timeout:
```java
await().atMost(Duration.ofSeconds(10))
       .untilAsserted(() -> assertThat(orderRepo.find(id).status()).isEqualTo(CANCELLED));
```
'''),

E(topic='microservices', q='What should be mocked?',
  md='''
Mock what is **outside** the unit under test and **slow, non-deterministic or external**: other services' HTTP APIs (WireMock), third-party providers (payment gateway, email), the clock (`Clock` bean), and random/UUID generators.

**Don't mock:** your own domain objects or simple value classes, or the database/Kafka in integration tests (use Testcontainers instead). Too many mocks test the implementation instead of the behaviour, and break on every refactor.
'''),

# ---------------------------------------------------------------- design / code structure
E(topic='microservices', q='Why separate application and domain layers?', aka=['Suggested package structure', 'How do you keep controllers thin?', 'Where should transactions begin?'],
  md='''
- **Domain layer:** business rules (entities, value objects, domain services), with no Spring, HTTP or DB code. Easy to unit test and stable.
- **Application layer:** use cases (`PlaceOrderService`). It orchestrates the domain, repositories and ports; this is where **transactions begin** (`@Transactional` on the use-case method).
- **Adapters/infrastructure:** controllers, JPA repositories, Kafka publishers and REST clients.

**Thin controllers:** a controller only maps HTTP to a command, validates, calls one application service, and maps the result to a response DTO. No business logic, no repositories.

```text
com.shop.order
 ├─ api          (controllers, DTOs)
 ├─ application  (use cases, @Transactional)
 ├─ domain       (Order, OrderLine, rules)
 └─ infrastructure (JPA, Kafka, HTTP clients)
```
Keep remote calls **outside** DB transactions where possible, so a slow service does not hold locks.
'''),

E(topic='microservices', q='How Do You Design a Microservice from Scratch?', aka=['Low level design for extensibility'],
  md='''
1. **Understand the capability:** use cases, requirements and non-functional needs (load, latency, availability).
2. **Define boundaries and data ownership:** which entities this service owns; what it reads from others (via events or APIs).
3. **Design the API** (OpenAPI first): resources, DTOs, error format (`ProblemDetail`), versioning, idempotency keys.
4. **Events:** what it publishes and consumes, with schemas.
5. **Data model:** its own DB, indexes, migrations (Flyway).
6. **Resilience:** timeouts, retries, circuit breakers, bulkheads; outbox for events.
7. **Security:** OAuth2 resource server, scopes, input validation.
8. **Observability:** health probes, metrics, tracing, structured logs.
9. **Testing:** unit, Testcontainers, contract tests.
10. **Delivery:** Dockerfile, Helm chart, CI/CD, config via environment/Config Server.

For **extensibility**, use the Strategy pattern and interfaces for things that vary (payment providers, notification channels), so a new option is a new class, not an `if/else` edit.
'''),

E(topic='microservices', q='What is a health check pattern in microservices?', aka=[], topic_only=True, md='''
See "What is a health check?". Actuator `/actuator/health` with liveness and readiness groups lets Kubernetes restart stuck pods and route traffic only to ready ones.
'''),

E(topic='microservices', q='How do you handle out-of-order events?',
  md='''
- **Partition by entity key** (Kafka) so events for one entity are ordered.
- Add a **version/sequence number** per entity to each event; the consumer stores the last applied version and **ignores** older ones (or parks events that arrive too early until the gap is filled).
- Prefer events that carry the **full current state** (event-carried state transfer), so applying the latest one is enough.
- Use **commutative** updates where possible (increments instead of set), so order matters less.
'''),

E(topic='microservices', q='How do you design for auditability?',
  md='''
- An **append-only audit log** of who did what, when and from where (user id, trace id, before/after values).
- **Never update money/state in place without history**: use ledger entries or event sourcing for critical domains.
- Immutable storage for audit (a WORM S3 bucket, a separate DB with restricted access).
- Correlation/trace ids linking API requests, events and DB changes.
- Hibernate Envers or CDC (Debezium) to capture row-level changes.
- Retention rules and PII masking to meet regulations.
'''),

E(topic='microservices', q='How do you choose between orchestration and choreography?',
  aka=['Explain the concept of service orchestration and service choreography in microservices architectures, and discuss the benefits and considerations of each approach.',
       'Explain the concept of service orchestration and service choreography in microservices architectures, and discuss',
       'Choreography and orchestration'],
  md='''
| | Choreography | Orchestration |
|---|---|---|
| Control | Decentralized: services react to events | Central orchestrator sends commands |
| Coupling | Low; publishers don't know consumers | Orchestrator knows every participant |
| Visibility | Flow is spread across services; hard to follow | Whole flow in one place (state machine) |
| Change | Adding a listener is easy; changing the flow is hard | Change the flow in one place |
| Failure handling | Each service handles compensations | Orchestrator drives retries and compensations |
| Tools | Kafka/RabbitMQ events | Temporal, Camunda/Zeebe, AWS Step Functions, a custom state machine |

**Choose choreography** for simple flows (2-4 steps) and broadcast-style reactions (send an email, update analytics). **Choose orchestration** for long or complex business processes with many steps, timeouts and compensations (loan approval, order fulfilment), where you need visibility and control.
'''),

E(topic='microservices', q='How do you return the order status to the user?', aka=['How does the user know when the order is confirmed?', 'Why not make notification part of the synchronous flow?', 'What if the client retries order creation?'],
  md='''
1. `POST /orders` with an **Idempotency-Key** header creates the order as `PENDING` and returns **202** with the order id. A retry with the same key returns the **same** order instead of creating a new one.
2. The saga runs asynchronously (payment, stock).
3. The user sees the status by **polling** `GET /orders/{id}`, or by a **push** (WebSocket/SSE, mobile push), and gets a confirmation email.

**Why notifications are not in the synchronous flow:** the email/SMS provider is slow and sometimes down; the order must not fail or wait because of it. Publish `OrderConfirmed` and let a notification service send it (with retries).
'''),

E(topic='microservices', q='Explain consistency, idempotency, ordering, and compensation.',
  md='''
These four ideas come up in every distributed design answer:
- **Consistency:** across services it is usually **eventual**. Each service is strongly consistent inside its own DB; others catch up through events.
- **Idempotency:** doing the same operation twice has the same effect as once. Needed because retries and at-least-once delivery create duplicates (idempotency keys, unique event ids, conditional updates).
- **Ordering:** guaranteed only per key/partition. Partition by entity id and use version numbers to ignore stale events.
- **Compensation:** there is no distributed rollback, so a saga undoes completed steps with new business actions (refund, release stock).

> **How to say it in an interview:** "Each step is a local transaction, published with an outbox, consumed idempotently, ordered per entity, and undone by compensations if a later step fails."
'''),

E(topic='microservices', q='Explain transaction boundaries around JPA and remote calls.',
  md='''
- Put `@Transactional` on the **application service** (use-case) method, not on controllers or repositories.
- **Do not make remote calls (HTTP, Kafka send) inside a DB transaction.** A slow call keeps the connection and row locks open, the DB pool runs dry, and if the transaction later rolls back, the remote side effect cannot be undone.
- Pattern: read what you need, then **call remote services outside** the transaction, then open a **short transaction** to write the result plus an **outbox** event.

```java
public void placeOrder(Cmd c) {
    PriceQuote q = pricingClient.quote(c);      // remote call: no transaction
    txTemplate.executeWithoutResult(s -> {      // short local transaction
        Order o = orderRepo.save(Order.from(c, q));
        outbox.save(OrderPlaced.of(o));
    });
}
```
- Remember that `@Transactional` works through a proxy: **self-invocation** (`this.method()`) bypasses it, and only public methods are covered by default.
'''),
]

# entries marked topic_only are informational duplicates; drop them so they don't add noise
ENTRIES = [e for e in ENTRIES if not e.get('topic_only')]
