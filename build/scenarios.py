"""Scenario-based interview questions written for the site (not taken from the notes).

Format of `md`: blank-line separated blocks. `### ` sub-heading, `- ` bullet, `> ` callout,
``` fenced code ```, `| a | b |` table rows (first row = header), anything else = paragraph.
"""

SCENARIOS = [
    # ------------------------------------------------------------------ Kafka
    dict(topic='messaging', anim='kafka', q='Scenario: Your Kafka consumer processed an order event, then crashed before committing the offset. After restart the same event is processed again and the customer is charged twice. How do you fix it?', md='''
This is normal **at-least-once** behaviour: the offset is committed after processing, so a crash in between causes a redelivery. Kafka will not prevent it; the consumer must be **idempotent**.

### Fix
- Give every event a unique `eventId` (or use the business key, e.g. `orderId + action`).
- Store processed ids in a table with a **unique constraint** in the **same DB transaction** as the business change.
- If the insert fails with a duplicate-key error, skip the event and commit the offset.
- For payments, also send an **idempotency key** to the payment provider so a retried charge is not executed twice.

```java
@KafkaListener(topics = "orders", groupId = "billing")
@Transactional
public void onOrder(OrderEvent e, Acknowledgment ack) {
    if (processedRepo.existsById(e.eventId())) { ack.acknowledge(); return; }
    billingService.charge(e.orderId(), e.amount(), /* idempotencyKey */ e.eventId());
    processedRepo.save(new ProcessedEvent(e.eventId()));   // unique PK -> duplicate fails
    ack.acknowledge();                                      // commit offset after DB commit
}
```

```properties
spring.kafka.consumer.enable-auto-commit=false
spring.kafka.listener.ack-mode=manual
```

> Interview line: "Exactly-once inside Kafka (transactions) does not cover my database or an external payment API, so I design consumers to be idempotent and treat duplicates as expected."
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: Events for the same order (CREATED, PAID, SHIPPED) are sometimes processed out of order. How do you guarantee ordering?', md='''
Kafka only guarantees order **within a partition**. Out-of-order processing happens when related events land in different partitions or when the consumer processes one partition in parallel.

### Checklist
- Use the **orderId as the record key** so all events of one order go to the same partition.
- Producer: `enable.idempotence=true` (default in recent clients) so retries do not reorder or duplicate; keep `max.in.flight.requests.per.connection <= 5`.
- Consumer: do not hand records of one partition to an unordered thread pool. If you need parallelism, parallelise **by key** (e.g. Confluent parallel consumer with key ordering) or add partitions.
- Adding partitions later **changes key → partition mapping**; plan the partition count up front.
- Defend anyway: store a `version`/sequence per order and ignore stale events (`if (event.version <= order.version) skip`).

```java
kafkaTemplate.send("order-events", order.getId(), event);   // key = orderId
```

| Situation | Ordered? |
|---|---|
| Same key, same partition, single consumer thread | Yes |
| No key (round-robin / sticky partitioner) | No |
| Same partition, records processed by a thread pool | No |
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: Consumer lag on the "payments" topic keeps growing during a sale. How do you investigate and fix it?', md='''
Lag = latest offset − committed offset. Growing lag means consumers process slower than producers write.

### Investigate
- Check lag per partition (`kafka-consumer-groups.sh --describe --group billing`). One hot partition → **key skew**; all partitions → **slow processing** or too few consumers.
- Look at processing time per record, DB latency, external API latency, GC pauses and **rebalance storms** (logs show frequent "Revoking partitions").

### Fix
- Scale consumers up to the **partition count** (extra consumers sit idle); increase partitions if needed.
- Make processing cheaper: batch DB writes, async I/O, cache lookups, avoid a remote call per record.
- Tune `max.poll.records` and `max.poll.interval.ms` so slow batches do not cause the consumer to be kicked out (which causes rebalances and more lag).
- Hot key: spread it (key = `merchantId#bucket`) if strict per-merchant order is not required.
- Poison messages: send to a **dead-letter topic** after N retries instead of blocking the partition.

```bash
kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --group billing
```
'''),
    dict(topic='messaging', q='Scenario: A malformed message keeps failing and blocks the whole partition. What do you do?', md='''
A "poison pill" retried forever stops every later record on that partition. Use **bounded retries + a dead-letter topic (DLT)**.

```java
@Bean
DefaultErrorHandler errorHandler(KafkaTemplate<Object, Object> template) {
    var recoverer = new DeadLetterPublishingRecoverer(template);          // -> payments.DLT
    var backoff = new ExponentialBackOffWithMaxRetries(3);
    backoff.setInitialInterval(1_000);
    var handler = new DefaultErrorHandler(recoverer, backoff);
    handler.addNotRetryableExceptions(DeserializationException.class, ValidationException.class);
    return handler;
}
```

- Deserialization errors: use `ErrorHandlingDeserializer` so the bad bytes reach the error handler instead of crashing the poll loop.
- Non-retryable errors (validation) go straight to the DLT; transient errors (timeouts) get retries with backoff.
- For long retries without blocking, use **retry topics** (`@RetryableTopic`) with increasing delays.
- Monitor the DLT, alert on it, and build a re-drive tool after the bug is fixed.
'''),
    dict(topic='messaging', q='Scenario: You save an order in the database and then publish an event to Kafka. Sometimes the DB commit succeeds but the publish fails (or the reverse). How do you make it reliable?', md='''
This is the **dual-write problem**: two systems cannot be updated atomically without a distributed transaction.

### Transactional Outbox
1. In the same DB transaction, insert the order **and** an `outbox` row with the event payload.
2. A relay (scheduler or **Debezium CDC**) reads unsent outbox rows and publishes them to Kafka.
3. Mark rows as sent (or delete them). If publishing fails, the relay retries.

```java
@Transactional
public Order place(OrderRequest r) {
    Order o = orderRepo.save(Order.from(r));
    outboxRepo.save(new OutboxEvent(o.getId(), "OrderCreated", toJson(o)));
    return o;                      // both rows commit or neither does
}
```

Delivery becomes **at-least-once**, so consumers must stay idempotent. Order Created → Outbox row → Relay/CDC → Kafka → Consumers
'''),
    dict(topic='messaging', q='Scenario: How do you design the Kafka topic for a payment platform handling 20,000 payments per second?', md='''
### Sizing
- Throughput per partition depends on message size and consumer work; assume a consumer handles ~1,000 msg/s with its DB writes → **at least 20 partitions**; choose **48** for headroom and future consumers (partitions are hard to change because they change key mapping).
- Key = `paymentId` (or `accountId` if per-account order is required).
- `replication.factor=3`, `min.insync.replicas=2`, producer `acks=all`, `enable.idempotence=true`.
- Retention: 7 days for replay; compacted topic for "latest payment state" if needed.
- Use Avro/Protobuf with a **schema registry** and backward-compatible changes.

| Setting | Value | Why |
|---|---|---|
| partitions | 48 | parallelism + headroom |
| replication.factor | 3 | survive a broker loss |
| min.insync.replicas | 2 | acks=all needs 2 copies |
| cleanup.policy | delete (7d) | replay window |
'''),
    # ------------------------------------------------------------------ Payments
    dict(topic='payments', q='Scenario: The user clicks "Pay" twice (or the mobile app retries after a timeout). How do you make sure the card is charged only once?', md='''
Use an **idempotency key** end to end.

1. The client generates a UUID per checkout attempt and sends it in the `Idempotency-Key` header.
2. The server stores `(key, request hash, status, response)` with a **unique constraint**.
3. Same key again: if finished, return the **stored response**; if still in progress, return 409/202; if the body differs, return 422.
4. Pass the same key to the payment provider (Stripe, Razorpay, etc. support it).

```java
@PostMapping("/payments")
public ResponseEntity<PaymentResponse> pay(@RequestHeader("Idempotency-Key") String key,
                                           @RequestBody PaymentRequest req) {
    return idempotencyStore.find(key)
        .map(saved -> ResponseEntity.ok(saved.response()))
        .orElseGet(() -> {
            idempotencyStore.reserve(key, hash(req));          // INSERT ... unique(key)
            PaymentResponse res = gateway.charge(req, key);    // provider-side idempotency too
            idempotencyStore.complete(key, res);
            return ResponseEntity.status(201).body(res);
        });
}
```

> Also disable the Pay button after the first click, but never rely on the UI alone.
'''),
    dict(topic='payments', q='Scenario: The payment gateway times out. You do not know if the customer was charged. What do you do?', md='''
A timeout means **unknown**, not failed. Never blindly retry a charge and never tell the user "failed".

- Mark the payment `PENDING` / `UNKNOWN` and show "Payment is being confirmed".
- Query the provider's **status API** with your payment reference (or idempotency key) — retry the status check with backoff.
- Listen for the provider **webhook** (signed; verify the signature) which reports the final state.
- A **reconciliation job** compares your records with the provider's settlement report daily and fixes mismatches (auto-refund duplicates, mark lost captures).
- If retrying the charge is necessary, retry **with the same idempotency key**.

| State | Meaning |
|---|---|
| INITIATED | row created, not sent |
| PENDING | sent, outcome unknown |
| SUCCEEDED / FAILED | confirmed by status API or webhook |
| REFUNDED | money returned |
'''),
    dict(topic='payments', q='Scenario: Design the payment flow for an e-commerce order across Order, Payment and Inventory services. How do you keep data consistent?', md='''
Use a **Saga** (sequence of local transactions with compensations) instead of 2PC.

### Orchestrated saga
1. Order service creates order `PENDING`.
2. Inventory reserves stock → `StockReserved`.
3. Payment charges the card → `PaymentCompleted`.
4. Order becomes `CONFIRMED`.

If payment fails → **compensate**: release stock, mark order `CANCELLED`. Each step publishes events through an **outbox**, and every handler is idempotent.

Create order → Reserve stock → Charge payment → Confirm order

| Step fails | Compensation |
|---|---|
| Reserve stock | cancel order |
| Charge payment | release stock, cancel order |
| Confirm order | refund payment, release stock |

- Use **orchestration** (a central saga coordinator / workflow engine like Temporal or Camunda) when the flow has many steps; **choreography** (services react to events) for 2–3 simple steps.
- Payments are the step that is hardest to undo, so run it **as late as possible** and use reservation (authorize) → capture.
'''),
    dict(topic='payments', q='Scenario: How do you store money and balances so that amounts are always correct?', md='''
- Never use `double`/`float` for money. Use `BigDecimal` with explicit scale and `RoundingMode`, or store **minor units** as `long` (paise/cents).
- Store the **currency** with every amount (`ISO-4217` code).
- Use a **double-entry ledger**: every movement creates a debit and a credit entry that sum to zero; balances are derived (or cached) from immutable entries.
- Update balances with **optimistic locking** (`@Version`) or `SELECT ... FOR UPDATE` to avoid lost updates under concurrency.

```java
BigDecimal total = price.multiply(BigDecimal.valueOf(qty))
                        .setScale(2, RoundingMode.HALF_EVEN);
System.out.println(0.1 + 0.2);                                   // 0.30000000000000004
System.out.println(new BigDecimal("0.1").add(new BigDecimal("0.2"))); // 0.3
```

| account | debit | credit |
|---|---|---|
| customer_wallet | 500.00 | |
| merchant_payable | | 490.00 |
| platform_fees | | 10.00 |
'''),
    dict(topic='payments', q='Scenario: Two refund requests for the same payment arrive at the same time and both succeed, refunding more than was paid. How do you prevent it?', md='''
This is a **race condition** (check-then-act). Both requests read "refundable = 500" before either writes.

### Options
- **Pessimistic lock**: `SELECT ... FOR UPDATE` on the payment row inside the transaction, then check and update.
- **Optimistic lock**: `@Version` on the entity; the second commit fails with `OptimisticLockException` and is retried or rejected.
- **Atomic conditional update**: let the database enforce the rule.

```sql
UPDATE payment
SET refunded_amount = refunded_amount + :amount
WHERE id = :id AND refunded_amount + :amount <= captured_amount;
-- 1 row updated = allowed, 0 rows = reject
```

Also require an idempotency key per refund request so a retried refund is not counted twice.
'''),
    dict(topic='payments', q='Scenario: How do you secure a payment API and stay PCI-DSS friendly?', md='''
- **Do not store card numbers**. Use the provider's hosted fields/SDK so the PAN goes directly to the provider; you keep only a **token** and the last 4 digits.
- TLS 1.2+ everywhere, mTLS between internal services, HSTS.
- OAuth2/JWT for callers; check **object-level authorization** (this user owns this payment).
- Verify **webhook signatures** (HMAC) and reject old timestamps to stop replay.
- Rate limiting and fraud checks (velocity, device fingerprint, 3-D Secure).
- Secrets in a vault/KMS, never in code; mask sensitive data in logs.
- Audit log of every state change (who, what, when).
'''),
    # ------------------------------------------------------------------ System design
    dict(topic='system-design', q='Scenario: Design a URL shortener that handles 100 million new URLs per month and 10x more reads.', md='''
### Numbers
- Writes: 100M / month ≈ **40 writes/s**, reads ≈ **400/s** average, peak maybe 4,000/s.
- 5 years × 1.2B URLs × ~500 bytes ≈ **3 TB**.

### Design
- **ID generation**: a 64-bit unique id (Snowflake or DB sequence ranges handed to each app node) → **Base62** → 7 characters (62^7 ≈ 3.5 trillion).
- **Storage**: key-value store (DynamoDB/Cassandra) or sharded MySQL: `short_code → long_url, created_at, expiry, owner`.
- **Read path**: CDN/edge → API → **Redis cache** (most traffic hits a small set of hot links) → DB. Return **301** (cacheable) or **302** (if you need click analytics).
- **Analytics**: publish click events to Kafka, aggregate asynchronously; never slow down the redirect.

Client → CDN → API (stateless) → Redis → DB

```java
static String base62(long id) {
    String chars = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
    StringBuilder sb = new StringBuilder();
    do { sb.append(chars.charAt((int) (id % 62))); id /= 62; } while (id > 0);
    return sb.reverse().toString();
}
```
'''),
    dict(topic='system-design', q='Scenario: Design a rate limiter that allows 100 requests per minute per user across 20 API servers.', md='''
A local in-memory counter is wrong with 20 servers; use a **shared store (Redis)** or enforce at the **API gateway**.

### Algorithms
| Algorithm | Pros | Cons |
|---|---|---|
| Fixed window | simple | bursts at window edges |
| Sliding window log | exact | memory per request |
| Sliding window counter | good accuracy, cheap | approximate |
| Token bucket | allows bursts, smooth | needs atomic refill |

### Token bucket in Redis (atomic with Lua)
```lua
-- KEYS[1]=bucket key, ARGV: capacity, refill_per_sec, now_ms
local b = redis.call('HMGET', KEYS[1], 'tokens', 'ts')
local tokens = tonumber(b[1]) or tonumber(ARGV[1])
local ts = tonumber(b[2]) or tonumber(ARGV[3])
tokens = math.min(tonumber(ARGV[1]), tokens + (ARGV[3] - ts) / 1000 * ARGV[2])
if tokens < 1 then return 0 end
redis.call('HMSET', KEYS[1], 'tokens', tokens - 1, 'ts', ARGV[3])
redis.call('PEXPIRE', KEYS[1], 120000)
return 1
```

- Return **429 Too Many Requests** with `Retry-After` and `X-RateLimit-Remaining` headers.
- If Redis is down: fail open (allow) for normal APIs, fail closed for login/OTP endpoints.
'''),
    dict(topic='system-design', q='Scenario: Your product page API takes 2 seconds under load because every request hits the database. How do you add caching safely?', md='''
### Cache-aside (most common)
1. Read from Redis; on miss read the DB and store with a **TTL**.
2. On update, write the DB, then **delete** the cache key (not update it) to avoid races.

```java
@Cacheable(cacheNames = "product", key = "#id")
public ProductDto get(long id) { return mapper.toDto(repo.findById(id).orElseThrow()); }

@CacheEvict(cacheNames = "product", key = "#p.id")
@Transactional
public void update(Product p) { repo.save(p); }
```

### Problems to mention
| Problem | Fix |
|---|---|
| Cache stampede (hot key expires, 1000 requests hit DB) | per-key lock / request coalescing, early refresh |
| Penetration (ids that do not exist) | cache null for a short TTL, Bloom filter |
| Avalanche (many keys expire together) | random jitter on TTL |
| Stale data | short TTL + evict on write, or CDC-based invalidation |

Measure the hit ratio and p99 latency before and after.
'''),
    dict(topic='system-design', q='Scenario: Design a notification system that sends email, SMS and push notifications to millions of users.', md='''
### Components
- **Notification API**: validates request, checks user preferences / opt-outs, deduplicates with an idempotency key, stores a record.
- **Kafka topics per channel** (`notif.email`, `notif.sms`, `notif.push`) with priority topics for OTPs.
- **Channel workers** call providers (SES/SendGrid, Twilio, FCM/APNs) with retries + backoff, circuit breakers per provider and a **fallback provider**.
- **Template service** (localized templates), **rate limits** per user and per provider.
- **Status tracking** via provider callbacks; DLT for permanent failures.

API → Preferences + Dedup → Kafka → Channel workers → Providers → Status callbacks

- OTPs: high priority, short TTL, never batched. Marketing: batched, throttled, respect quiet hours.
- Scale workers horizontally by partitions; keep them stateless.
'''),
    dict(topic='system-design', q='Scenario: Design a ticket-booking system where thousands of users try to book the same seats at the same moment.', md='''
The core problem is **contention on a few rows**. Avoid holding DB locks while the user pays.

1. User selects seats → **temporary hold** with an expiry (e.g. 10 minutes).
2. Implement the hold atomically: `UPDATE seat SET status='HELD', hold_id=?, expires_at=? WHERE id IN (...) AND status='AVAILABLE'` — the number of rows updated tells you who won. Or Redis `SET seat:123 holdId NX PX 600000`.
3. Payment within the hold window → status `BOOKED`.
4. Expired holds are released by a scheduler (or Redis TTL).

- Put a **virtual waiting room / queue** in front for big launches to smooth traffic.
- Read-heavy seat maps come from a cache that is updated by events; the final check is always against the source of truth.
- Idempotency key on "confirm booking" so retries do not double book.
'''),
    dict(topic='system-design', q='Scenario: Your service runs in one region. How do you design for high availability and disaster recovery?', md='''
- **Within a region**: at least 2–3 Availability Zones, stateless app instances behind a load balancer, auto-scaling, health checks, Multi-AZ database.
- **Define targets**: RPO (how much data you may lose) and RTO (how fast you must recover).

| Strategy | RTO | Cost |
|---|---|---|
| Backup & restore | hours | low |
| Pilot light | tens of minutes | medium |
| Warm standby | minutes | higher |
| Active-active multi-region | seconds | highest (data conflicts) |

- Replicate data cross-region (async → small RPO), keep infrastructure as code so a region can be rebuilt, and **test failover** regularly (game days).
- Use DNS health-check failover (Route 53) or a global load balancer.
'''),
    # ------------------------------------------------------------------ Circuit breaker / Resilience4j
    dict(topic='microservices', anim='circuitbreaker', q='Scenario: The payment service is down and every order request now waits 30 seconds and the order service runs out of threads. How do you stop the cascading failure?', md='''
Threads are blocked waiting on a dead dependency. Fix it with **timeouts + circuit breaker + bulkhead + fallback**.

```java
@CircuitBreaker(name = "payment", fallbackMethod = "paymentPending")
@Bulkhead(name = "payment")                       // cap concurrent calls
@TimeLimiter(name = "payment")                    // e.g. 2s
public CompletableFuture<PaymentResult> charge(Order o) {
    return CompletableFuture.supplyAsync(() -> paymentClient.charge(o));
}

private CompletableFuture<PaymentResult> paymentPending(Order o, Throwable t) {
    outbox.save(new RetryPayment(o.getId()));     // finish later
    return CompletableFuture.completedFuture(PaymentResult.pending(o.getId()));
}
```

- **Timeout** always (HTTP client connect/read timeouts too).
- **Circuit breaker** opens after the failure rate passes the threshold and fails fast.
- **Bulkhead** isolates the payment calls so other endpoints keep their threads.
- **Fallback** gives a degraded but correct answer ("payment pending").
'''),
    dict(topic='microservices', anim='circuitbreaker', q='Scenario: How do you configure Resilience4j retry and circuit breaker together, and in what order do they run?', md='''
With the Spring Boot annotations the default aspect order is **Retry ( CircuitBreaker ( RateLimiter ( TimeLimiter ( Bulkhead ( call ) ) ) ) )** — retry is the outermost, so each retry attempt is counted by the circuit breaker, and once the breaker is OPEN the retries fail fast.

```yaml
resilience4j:
  retry:
    instances:
      inventory:
        maxAttempts: 3
        waitDuration: 200ms
        enableExponentialBackoff: true
        exponentialBackoffMultiplier: 2
        retryExceptions: [java.io.IOException, java.util.concurrent.TimeoutException]
        ignoreExceptions: [com.shop.BusinessException]
  circuitbreaker:
    instances:
      inventory:
        slidingWindowType: COUNT_BASED
        slidingWindowSize: 20
        minimumNumberOfCalls: 10
        failureRateThreshold: 50
        slowCallRateThreshold: 80
        slowCallDurationThreshold: 1s
        waitDurationInOpenState: 20s
        permittedNumberOfCallsInHalfOpenState: 3
```

```java
@Retry(name = "inventory")
@CircuitBreaker(name = "inventory", fallbackMethod = "unknownStock")
public Stock check(String sku) { return inventoryClient.stock(sku); }
```

- Retry only **transient** errors and only **idempotent** operations.
- Add jitter/backoff so retries do not hammer a recovering service.
- Watch the metrics at `/actuator/circuitbreakers` and `/actuator/metrics/resilience4j.circuitbreaker.state`.
'''),
    dict(topic='microservices', anim='circuitbreaker', q='Scenario: The circuit breaker keeps opening for a downstream service even though only a few requests fail. What could be wrong?', md='''
### Typical causes
- `minimumNumberOfCalls` too low: 2 failures out of 3 calls = 66% → opens at low traffic.
- **Slow calls** count as failures (`slowCallDurationThreshold` too strict, e.g. 500 ms while p99 is 800 ms).
- Business exceptions (404 "not found", validation 400) are recorded as failures. Add them to `ignoreExceptions` or use `recordExceptions` for only technical errors.
- One instance name shared by several unrelated endpoints, so failures of one endpoint open the breaker for all.
- Retries outside the breaker multiply the recorded failures.

```yaml
resilience4j.circuitbreaker.instances.catalog:
  minimumNumberOfCalls: 20
  slowCallDurationThreshold: 2s
  recordExceptions: [java.io.IOException, java.util.concurrent.TimeoutException, org.springframework.web.client.HttpServerErrorException]
  ignoreExceptions: [org.springframework.web.client.HttpClientErrorException$NotFound]
```
'''),
    dict(topic='microservices', q='Scenario: When would you use Resilience4j RateLimiter, Bulkhead and TimeLimiter? Give an example for each.', md='''
| Module | Protects against | Example |
|---|---|---|
| **RateLimiter** | calling a dependency too often | partner API allows 50 calls/s → `limitForPeriod: 50, limitRefreshPeriod: 1s` |
| **Bulkhead** (semaphore / thread pool) | one slow dependency using all threads | max 20 concurrent calls to the PDF service |
| **TimeLimiter** | waiting forever | cancel the async call after 2 s |
| **Retry** | transient failures | retry 3 times on IOException with backoff |
| **CircuitBreaker** | repeatedly calling a broken service | open at 50% failures, test again after 30 s |

```java
@RateLimiter(name = "partnerApi")
@Bulkhead(name = "pdf", type = Bulkhead.Type.THREADPOOL)
@TimeLimiter(name = "pdf")
public CompletableFuture<byte[]> render(Invoice i) { return CompletableFuture.supplyAsync(() -> pdf.render(i)); }
```

```yaml
resilience4j:
  ratelimiter.instances.partnerApi: { limitForPeriod: 50, limitRefreshPeriod: 1s, timeoutDuration: 0 }
  thread-pool-bulkhead.instances.pdf: { maxThreadPoolSize: 10, coreThreadPoolSize: 5, queueCapacity: 20 }
  timelimiter.instances.pdf: { timeoutDuration: 2s, cancelRunningFuture: true }
```
'''),
    dict(topic='microservices', q='Scenario: Your retry logic caused an outage: when a downstream service slowed down, traffic to it tripled. Why, and how do you retry safely?', md='''
Every client retried immediately, so each failing request became 3 requests (a **retry storm**). Nested retries (gateway + service + client) multiply further: 3 × 3 × 3 = 27 calls.

### Safe retries
- Retry in **one layer only**.
- **Exponential backoff with jitter** (`200ms, 400ms, 800ms ± random`).
- Small **max attempts** and a **retry budget** (e.g. retries ≤ 10% of traffic).
- Only retry transient errors (timeouts, 503) and **idempotent** operations, or use an idempotency key.
- Put a **circuit breaker** around the retries so they stop when the dependency is clearly down.
- Respect `Retry-After` headers.
'''),
    # ------------------------------------------------------------------ Design patterns
    dict(topic='design-patterns', q='Scenario: The payment module supports Card, UPI and Wallet, and new methods are added often. Every new method means editing a big if-else. Which pattern fixes it?', md='''
Use the **Strategy** pattern (plus Spring's map injection as a simple factory). Each payment method is a class; adding one means adding a class, not editing existing code (**Open/Closed Principle**).

```java
public interface PaymentStrategy {
    PaymentMethod method();
    PaymentResult pay(PaymentRequest request);
}

@Component class CardPayment implements PaymentStrategy {
    public PaymentMethod method() { return PaymentMethod.CARD; }
    public PaymentResult pay(PaymentRequest r) { /* card gateway */ return PaymentResult.ok(); }
}

@Component class UpiPayment implements PaymentStrategy {
    public PaymentMethod method() { return PaymentMethod.UPI; }
    public PaymentResult pay(PaymentRequest r) { /* UPI collect */ return PaymentResult.ok(); }
}

@Service
public class PaymentService {
    private final Map<PaymentMethod, PaymentStrategy> strategies;
    PaymentService(List<PaymentStrategy> all) {
        strategies = all.stream().collect(Collectors.toMap(PaymentStrategy::method, s -> s));
    }
    public PaymentResult pay(PaymentRequest r) {
        return Optional.ofNullable(strategies.get(r.method()))
            .orElseThrow(() -> new UnsupportedPaymentMethod(r.method()))
            .pay(r);
    }
}
```
'''),
    dict(topic='design-patterns', q='Scenario: After an order is placed you must send email, update loyalty points and notify analytics, and the list keeps growing. Which pattern do you use?', md='''
**Observer** (publish/subscribe). The order service publishes one event; listeners react independently, so new reactions do not touch the order code.

In-process with Spring events:

```java
public record OrderPlaced(long orderId, long customerId, BigDecimal total) {}

@Service
class OrderService {
    private final ApplicationEventPublisher events;
    @Transactional
    public void place(Order o) {
        repo.save(o);
        events.publishEvent(new OrderPlaced(o.getId(), o.getCustomerId(), o.getTotal()));
    }
}

@Component
class LoyaltyListener {
    @TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)   // only if the order committed
    @Async
    public void on(OrderPlaced e) { loyalty.addPoints(e.customerId(), e.total()); }
}
```

Across services use Kafka (same idea, durable). `@TransactionalEventListener(AFTER_COMMIT)` avoids sending an email for an order that was rolled back.
'''),
    dict(topic='design-patterns', q='Scenario: An Order object has 15 fields, many optional, and constructors with long parameter lists cause bugs. What pattern helps?', md='''
The **Builder** pattern: readable construction, optional fields, validation in one place, and an immutable result.

```java
public final class Order {
    private final String id; private final String customerId; private final List<Item> items;
    private final String coupon; private final Address shipping;

    private Order(Builder b) {
        this.id = b.id; this.customerId = b.customerId; this.items = List.copyOf(b.items);
        this.coupon = b.coupon; this.shipping = b.shipping;
    }
    public static Builder builder() { return new Builder(); }

    public static class Builder {
        private String id, customerId, coupon; private List<Item> items = new ArrayList<>(); private Address shipping;
        public Builder id(String v) { id = v; return this; }
        public Builder customer(String v) { customerId = v; return this; }
        public Builder item(Item v) { items.add(v); return this; }
        public Builder coupon(String v) { coupon = v; return this; }
        public Builder shipTo(Address v) { shipping = v; return this; }
        public Order build() {
            if (customerId == null || items.isEmpty()) throw new IllegalStateException("customer and items required");
            return new Order(this);
        }
    }
}

Order o = Order.builder().id("o-1").customer("c-9").item(new Item("sku-1", 2)).coupon("NEW10").build();
```

In Spring projects Lombok's `@Builder` generates the same code; Java records + static factory methods cover small objects.
'''),
    dict(topic='design-patterns', q='Scenario: Before any payment you must run checks in sequence: validation, fraud check, limit check, KYC check, and teams add new checks often. Which pattern?', md='''
**Chain of Responsibility**: each check is a handler; the chain stops at the first failure. Order is configurable and new checks are new classes.

```java
public interface PaymentCheck { void check(PaymentRequest r); }   // throw to stop the chain

@Component @Order(1) class ValidationCheck implements PaymentCheck { public void check(PaymentRequest r) { /* amount > 0 ... */ } }
@Component @Order(2) class FraudCheck      implements PaymentCheck { public void check(PaymentRequest r) { /* risk score */ } }
@Component @Order(3) class LimitCheck      implements PaymentCheck { public void check(PaymentRequest r) { /* daily limit */ } }

@Service
class PaymentPipeline {
    private final List<PaymentCheck> checks;           // Spring injects them sorted by @Order
    PaymentPipeline(List<PaymentCheck> checks) { this.checks = checks; }
    void run(PaymentRequest r) { checks.forEach(c -> c.check(r)); }
}
```

The same pattern appears in Servlet filters, Spring Security's filter chain and Spring MVC interceptors.
'''),
    dict(topic='design-patterns', q='Scenario: You must integrate a legacy SOAP payment provider whose API looks nothing like your PaymentGateway interface. Which pattern?', md='''
The **Adapter** pattern: wrap the legacy client in a class that implements your interface and translates calls and data.

```java
public interface PaymentGateway { PaymentResult charge(Money amount, String token); }

public class LegacyBankAdapter implements PaymentGateway {
    private final LegacyBankSoapClient soap;
    public LegacyBankAdapter(LegacyBankSoapClient soap) { this.soap = soap; }

    @Override
    public PaymentResult charge(Money amount, String token) {
        DebitRequestV2 req = new DebitRequestV2();
        req.setAmtInPaise(amount.minorUnits());
        req.setCardRef(token);
        DebitResponseV2 res = soap.debit(req);
        return "00".equals(res.getRespCode()) ? PaymentResult.ok(res.getTxnId()) : PaymentResult.failed(res.getRespMsg());
    }
}
```

The rest of the application depends only on `PaymentGateway` (Dependency Inversion), so the provider can be swapped or mocked in tests.
'''),
    dict(topic='design-patterns', q='Scenario: You need logging, metrics and permission checks around many service methods without changing them. Which pattern, and how does Spring do it?', md='''
**Proxy / Decorator**. Spring AOP creates a **proxy** around the bean (JDK dynamic proxy for interfaces, CGLIB subclass otherwise). Calls go through the proxy, which runs the advice and then the real method. `@Transactional`, `@Cacheable`, `@Async` and `@PreAuthorize` all work this way.

```java
@Aspect @Component
class TimingAspect {
    @Around("@annotation(com.shop.Timed)")
    Object time(ProceedingJoinPoint pjp) throws Throwable {
        long start = System.nanoTime();
        try { return pjp.proceed(); }
        finally { log.info("{} took {} ms", pjp.getSignature(), (System.nanoTime() - start) / 1_000_000); }
    }
}
```

> Trap: calling an annotated method from **another method of the same class** (self-invocation) bypasses the proxy, so `@Transactional`/`@Timed` does not apply.
'''),
    dict(topic='design-patterns', q='Scenario: A configuration object must exist once, be created lazily and be thread-safe. How do you implement a Singleton correctly, and what is the Spring alternative?', md='''
### Options
```java
// 1. Holder idiom: lazy + thread-safe, no locking on reads
public final class AppConfig {
    private AppConfig() {}
    private static class Holder { static final AppConfig INSTANCE = new AppConfig(); }
    public static AppConfig get() { return Holder.INSTANCE; }
}

// 2. Enum singleton: safe against reflection and serialization
public enum IdGenerator { INSTANCE; public long next() { return System.nanoTime(); } }

// 3. Double-checked locking needs volatile
private static volatile Cache instance;
public static Cache get() {
    if (instance == null) { synchronized (Cache.class) { if (instance == null) instance = new Cache(); } }
    return instance;
}
```

- Ways to break a classic singleton: reflection, serialization (fix with `readResolve`), cloning, multiple class loaders. The enum version resists the first three.
- In Spring, just make it a bean: beans are **singleton-scoped per container** by default, testable and injectable — prefer that over static singletons.
'''),
]

# Concept explainers that carry an animation (the notes had no dedicated question for these)
EXPLAINERS = [
    dict(topic='spring', anim='beanlifecycle', q='Explain the Spring bean life cycle in the correct order.', md='''
Spring creates every singleton bean when the context starts and destroys it when the context closes. Use the animation above to step through each phase.

| # | Phase | Hook you can use |
|---|---|---|
| 1 | Instantiation | constructor (constructor injection) |
| 2 | Populate properties | `@Autowired` fields / setters |
| 3 | Aware callbacks | `BeanNameAware`, `BeanFactoryAware`, `ApplicationContextAware` |
| 4 | Before initialization | `BeanPostProcessor.postProcessBeforeInitialization` |
| 5 | Init | `@PostConstruct` → `afterPropertiesSet()` → `@Bean(initMethod)` |
| 6 | After initialization | `BeanPostProcessor.postProcessAfterInitialization` (AOP proxies) |
| 7 | Ready | bean in use |
| 8 | Destroy | `@PreDestroy` → `DisposableBean.destroy()` → `@Bean(destroyMethod)` |

```java
@Component
public class CacheWarmer implements BeanNameAware, InitializingBean, DisposableBean {
    public CacheWarmer(ProductRepository repo) { System.out.println("1 constructor"); }
    @Autowired void setClock(Clock clock)     { System.out.println("2 setter injection"); }
    public void setBeanName(String name)       { System.out.println("3 BeanNameAware: " + name); }
    @PostConstruct void postConstruct()        { System.out.println("5a @PostConstruct"); }
    public void afterPropertiesSet()           { System.out.println("5b afterPropertiesSet"); }
    @PreDestroy void preDestroy()              { System.out.println("8a @PreDestroy"); }
    public void destroy()                      { System.out.println("8b destroy"); }
}
```

> Prototype beans get initialization callbacks but **no destroy callbacks** — the container does not track them after creation.
'''),
    dict(topic='spring', anim='springboot', q='What happens internally when a Spring Boot application starts (Spring Boot startup life cycle)?', md='''
`SpringApplication.run()` prepares the environment, creates the ApplicationContext, registers bean definitions (your components + auto-configuration filtered by `@Conditional`), runs post-processors, creates the singleton beans, starts the embedded server, runs `CommandLineRunner`s and publishes `ApplicationReadyEvent`.

```java
@SpringBootApplication
public class ShopApplication {
    public static void main(String[] args) { SpringApplication.run(ShopApplication.class, args); }

    @Bean CommandLineRunner seed(ProductRepository repo) {        // runs after the context is started
        return args -> repo.save(new Product("demo"));
    }

    @EventListener(ApplicationReadyEvent.class)
    public void ready() { log.info("Ready to serve traffic"); }
}
```

| Event | When |
|---|---|
| ApplicationStartingEvent | very start of run() |
| ApplicationEnvironmentPreparedEvent | Environment ready, context not created |
| ApplicationContextInitializedEvent | context created, no beans loaded |
| ApplicationPreparedEvent | bean definitions loaded, not refreshed |
| ApplicationStartedEvent | context refreshed, before runners |
| ApplicationReadyEvent | after runners: ready for traffic |
| ApplicationFailedEvent | startup failed |

> Debug auto-configuration with `--debug` (condition evaluation report) or `/actuator/conditions`.
'''),
    dict(topic='jvm', anim='jvm', q='Explain the Java (JVM) architecture: class loader, runtime data areas and execution engine.', md='''
Three parts:

- **Class Loader Subsystem** — Bootstrap → Platform → Application loaders with **parent-first delegation**; phases **Load → Link (verify, prepare, resolve) → Initialize**.
- **Runtime Data Areas** — Method Area/Metaspace (class metadata, statics), **Heap** (objects; Young = Eden + Survivors, Old), **Java Stack** per thread (frames with locals), **PC register** per thread, **Native method stack**.
- **Execution Engine** — Interpreter, **JIT** compiler (C1/C2) for hot code, **Garbage Collector**; **JNI** to call native libraries.

| Area | Shared? | Holds | Error when full |
|---|---|---|---|
| Heap | all threads | objects, arrays | OutOfMemoryError: Java heap space |
| Metaspace | all threads | class metadata | OutOfMemoryError: Metaspace |
| Java stack | per thread | frames, locals, references | StackOverflowError |
| PC register | per thread | current instruction | — |

```java
public class Demo {
    static int counter = 0;                 // Method Area (static)
    public static void main(String[] args) {
        int x = 10;                         // stack frame of main
        Order o = new Order();              // object in heap, reference on stack
        o.process();                        // new frame pushed
    }
}
```

> JDK = JRE + development tools (javac, jdb, jar); JRE = JVM + class libraries.
'''),
    dict(topic='messaging', anim='kafka', q='Explain Kafka architecture: topics, partitions, brokers, replication, producers and consumer groups.', md='''
- **Topic** — a named log of records, split into **partitions** (the unit of parallelism and ordering).
- **Broker** — a Kafka server; partitions are spread across brokers. Each partition has one **leader** (all reads/writes) and **followers** that replicate it. Followers that are caught up form the **ISR**.
- **Controller** (KRaft quorum, Zookeeper in old versions) — manages metadata and elects new leaders when a broker fails.
- **Producer** — chooses the partition (`hash(key) % partitions`, or sticky when no key) and sends to the leader; `acks=all` waits for the ISR.
- **Consumer group** — partitions are divided among the group's consumers; each partition goes to one consumer of the group. Different groups read independently. Progress is stored as **committed offsets** in `__consumer_offsets`.
- **Retention** — records stay for a time/size limit (or forever with compaction), so consumers can replay.

```java
// producer
props.put(ProducerConfig.ACKS_CONFIG, "all");
props.put(ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, true);
producer.send(new ProducerRecord<>("orders", order.getId(), json));

// consumer
@KafkaListener(topics = "orders", groupId = "billing", concurrency = "3")
public void listen(ConsumerRecord<String, String> r) { process(r.key(), r.value()); }
```

| Need | Kafka feature |
|---|---|
| Order per entity | same key → same partition |
| Scale consumers | more partitions + more consumers in a group |
| No data loss | RF=3, min.insync.replicas=2, acks=all |
| Fan-out to many systems | one consumer group per system |
'''),
]
