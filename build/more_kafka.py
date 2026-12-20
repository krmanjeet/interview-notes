"""More Kafka scenario questions (written for the site). Same md format as scenarios.py."""

ITEMS = [
    dict(topic='messaging', anim='kafka', q='Scenario: A broker that leads several partitions dies. What happens to producers and consumers, and can data be lost?', md='''
- The controller notices the broker left (session/heartbeat timeout) and elects a **new leader from the ISR** for each of its partitions.
- Producers get `NOT_LEADER_OR_FOLLOWER`, refresh metadata and resend; consumers fetch from the new leader. A short pause, no error for the app if retries are on.

### Can data be lost?
| Setting | Result |
|---|---|
| `acks=1`, leader dies before followers copy | records acknowledged but **lost** |
| `acks=all`, `min.insync.replicas=2`, RF=3 | acknowledged records survive one broker loss |
| `unclean.leader.election.enable=true` | an out-of-sync replica may become leader: **data loss**, but available |

> Production default for important data: RF=3, `min.insync.replicas=2`, `acks=all`, unclean election off. You trade a little availability (writes fail if only 1 replica is in sync) for no loss.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: Producers suddenly fail with NotEnoughReplicasException. What does it mean and what do you do?', md='''
The partition has fewer in-sync replicas than `min.insync.replicas`, so a write with `acks=all` is refused. Kafka is protecting you from silent data loss.

### Check
- Which brokers are down or slow (`kafka-topics.sh --describe --under-replicated-partitions`).
- Follower lag: disk full, network saturation, long GC, `replica.lag.time.max.ms` exceeded.

### Fix
- Bring the broker back / free disk; followers catch up and rejoin the ISR.
- Do **not** lower `min.insync.replicas` or switch to `acks=1` in panic for payment-like data; buffer or fail fast with a clear error instead.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: Your consumer group keeps rebalancing every few minutes and throughput collapses. Why, and how do you fix it?', md='''
A rebalance happens when a member joins, leaves or is **considered dead**. Frequent rebalances usually mean consumers are kicked out because processing is too slow.

### Common causes
- Processing a `poll()` batch takes longer than `max.poll.interval.ms` (default 5 min) → member is removed.
- Long GC pauses or blocked threads → heartbeats missed (`session.timeout.ms`).
- Pods restarting (OOM, failing liveness probes) or autoscaling up/down constantly.

### Fixes
- Lower `max.poll.records` or speed up processing; move slow I/O out of the poll loop.
- Use **cooperative sticky** assignment (`CooperativeStickyAssignor`) so only moved partitions pause.
- Use **static membership** (`group.instance.id`) so a quick pod restart does not trigger a rebalance.
- Make processing idempotent: a rebalance may redeliver the last uncommitted batch.

```properties
max.poll.records=100
max.poll.interval.ms=300000
partition.assignment.strategy=org.apache.kafka.clients.consumer.CooperativeStickyAssignor
group.instance.id=${HOSTNAME}
```
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: A bug wrote wrong data for 2 hours. How do you replay or reprocess messages in Kafka?', md='''
Kafka keeps records until retention expires, so a consumer can move its offsets back and read again.

### Steps
- Deploy the fixed consumer (idempotent, so reprocessing is safe).
- Stop the group, then reset offsets to a time:

```bash
kafka-consumer-groups.sh --bootstrap-server b1:9092 --group billing \\
  --topic orders --reset-offsets --to-datetime 2026-12-19T08:00:00.000 --execute
```

- Or use a **new consumer group** that reads from the start / a timestamp (`offsetsForTimes`) and writes corrections, leaving the live group untouched.
- If the bad data was **produced**, publish compensating/corrected events; you cannot edit records in a log.

> Retention must be longer than your worst detection time. Many teams keep 7 days for business topics.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: How do you implement retries with delay and a dead letter topic in Spring Kafka?', md='''
Do not retry forever in place: it blocks the partition. Use a few quick retries, then **non-blocking retry topics** with growing delay, then a **DLT**.

```java
@RetryableTopic(attempts = "4", backoff = @Backoff(delay = 1000, multiplier = 3),
                exclude = {ValidationException.class})          // bad data: straight to DLT
@KafkaListener(topics = "payments")
public void onPayment(PaymentEvent e) { service.process(e); }

@DltHandler
public void dlt(PaymentEvent e, @Header(KafkaHeaders.EXCEPTION_MESSAGE) String err) {
    alerting.notify(e.id(), err);                              // store for manual replay
}
```

| Error type | Action |
|---|---|
| Transient (timeout, 503) | retry with backoff |
| Permanent (bad JSON, validation) | DLT immediately |
| Downstream fully down | pause container / circuit breaker, do not burn retries |

> Retry topics break strict per-key ordering. If order matters, use blocking retries (`DefaultErrorHandler` with backoff) for that topic.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: Kafka disks are filling up fast on the brokers. What do you check and change?', md='''
- Which topics grow: `kafka-log-dirs.sh --describe`. Usually one topic with long retention or a producer loop.
- Retention per topic: `retention.ms`, `retention.bytes`; compacted topics need `cleanup.policy=compact` and a working cleaner thread.
- Compression: enable `compression.type=lz4/zstd` on producers (often 3–5x smaller).
- Replication factor: RF=3 triples storage; check you did not create topics with RF higher than needed.
- Short term: lower retention on the big topic, add disks/brokers and reassign partitions.

> Alert at 70% disk. A full disk takes the broker offline and can make partitions unavailable.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: Messages larger than 1 MB are rejected (RecordTooLargeException). What are your options?', md='''
- Best: put the payload in object storage (S3) and send a **reference** (claim-check pattern) in the event.
- Compress the payload (`compression.type=zstd`).
- If you must raise limits, change all three consistently: producer `max.request.size`, topic/broker `max.message.bytes`, consumer `max.partition.fetch.bytes` (and `replica.fetch.max.bytes`).

> Kafka works best with small records (KBs). Large messages hurt latency, memory and replication.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: You need to read a topic, transform records and write to another topic with exactly-once. How?', md='''
Use **Kafka transactions** (read-process-write). The output records and the consumer offsets are committed atomically.

```java
props.put(ProducerConfig.TRANSACTIONAL_ID_CONFIG, "enricher-1");
producer.initTransactions();
while (true) {
    var records = consumer.poll(Duration.ofMillis(200));
    producer.beginTransaction();
    for (var r : records) producer.send(new ProducerRecord<>("enriched", r.key(), enrich(r.value())));
    producer.sendOffsetsToTransaction(offsets(records), consumer.groupMetadata());
    producer.commitTransaction();                 // abortTransaction() on error
}
```

- Downstream consumers must use `isolation.level=read_committed`.
- In Spring: `spring.kafka.producer.transaction-id-prefix=tx-` and the listener container joins the transaction.
- Kafka Streams: just set `processing.guarantee=exactly_once_v2`.

> Exactly-once only covers Kafka-to-Kafka. A DB write or HTTP call inside the loop still needs idempotency or an outbox.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: You have 6 partitions and want to scale to 12 consumers. What happens and what should you do?', md='''
Only 6 consumers get partitions; the other 6 sit idle. Max parallelism in a group = number of partitions.

### Options
- Increase partitions (e.g. to 24). Warning: `hash(key) % partitions` changes, so new events for a key may go to another partition and **ordering across the change is lost** for a moment. Drain or accept it.
- Keep partitions but process each partition with a **key-ordered parallel consumer** (process different keys concurrently).
- Make processing faster (batching, async I/O) before adding consumers.

> Size partitions up front for peak throughput: partitions ≈ max(target MB/s ÷ per-partition producer MB/s, target ÷ per-consumer throughput).
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: A producer is slow and the app threads block on kafkaTemplate.send(). How do you tune the producer?', md='''
`send()` is async but blocks when the buffer is full (`buffer.memory`) or metadata is missing (`max.block.ms`).

| Setting | Effect |
|---|---|
| `linger.ms=5-20` | waits to build bigger batches → higher throughput |
| `batch.size=64KB` | bigger batches per partition |
| `compression.type=lz4` | less network and disk |
| `buffer.memory` | more room before blocking |
| `acks=all` + idempotence | safe; latency a few ms more |
| `delivery.timeout.ms` | upper bound for retries |

- Never call `.get()` on every send in a hot path; use the returned `CompletableFuture` callback and log failures.
- If brokers are unhealthy the buffer fills: fail fast and surface the error rather than blocking request threads forever.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: The schema of an event must change (add a field, rename a field). How do you do it without breaking consumers?', md='''
- Use a **Schema Registry** (Avro/Protobuf/JSON Schema) with compatibility mode `BACKWARD` (default) or `FULL`.
- **Add** fields as optional with defaults → old and new consumers keep working.
- **Rename/remove**: add the new field, dual-write both for a release, migrate consumers, then remove the old field later.
- Changing the meaning or type of a field = a **new event type or new topic** (`order-events-v2`).
- Deploy order for backward compatible changes: consumers first, then producers.

> Never break the contract of a topic other teams read; treat events like a public API.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: How do you secure a Kafka cluster in production?', md='''
- **Encryption in transit**: TLS listeners (`SASL_SSL`), also between brokers.
- **Authentication**: SASL/SCRAM, mTLS or OAuth (OAUTHBEARER); no `PLAINTEXT` listener reachable from apps.
- **Authorization**: ACLs per principal and topic (`Read` for consumer group X on topic Y, `Write` for producer). Deny by default.
- **Encryption at rest**: encrypted disks/volumes; encrypt sensitive fields (card data, PII) in the payload.
- Network: private subnets, security groups, no public brokers.
- Audit and quotas: client quotas stop one noisy app from taking down the cluster.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: How do you monitor Kafka in production? Which metrics matter?', md='''
| Metric | Why |
|---|---|
| Consumer lag per group/partition | consumers falling behind (Burrow, Kafka exporter) |
| Under-replicated partitions | broker or replication problem; should be 0 |
| Offline partitions / active controller count | availability |
| Request latency (produce/fetch p99) | broker slowness |
| ISR shrink/expand rate | flapping followers |
| Disk usage, network in/out | capacity |
| Producer error rate, retries | client side problems |

Alert on lag that **keeps growing**, under-replicated > 0 for minutes, and disk > 70%.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: You need to join a stream of orders with customer data and compute per-minute totals. Kafka Streams or a plain consumer?', md='''
Kafka Streams fits: it gives state stores, windowing, joins and exactly-once without extra infrastructure.

```java
KTable<String, Customer> customers = builder.table("customers");
builder.stream("orders", Consumed.with(Serdes.String(), orderSerde))
   .selectKey((k, o) -> o.customerId())
   .join(customers, (o, c) -> new EnrichedOrder(o, c))
   .groupByKey()
   .windowedBy(TimeWindows.ofSizeWithNoGrace(Duration.ofMinutes(1)))
   .aggregate(() -> 0L, (k, o, sum) -> sum + o.amountCents(), Materialized.with(Serdes.String(), Serdes.Long()))
   .toStream().to("customer-totals-per-minute");
```

- Both topics must be **co-partitioned** (same key, same partition count) for a KStream-KTable join; otherwise use a GlobalKTable.
- State is backed by changelog topics, so a restarted instance restores it.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: A consumer must call a slow external API for every record. How do you keep throughput high without losing ordering or messages?', md='''
- Batch: `poll()` many records, call the API in bulk if it supports it.
- Parallelise **by key** inside a partition (different orders concurrently, same order sequentially).
- Commit offsets only up to the **lowest fully processed offset** of each partition.
- Add timeouts + circuit breaker; when the API is down, **pause** the partitions (`consumer.pause()`) instead of spinning on retries, then resume.
- Keep each batch under `max.poll.interval.ms`.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: Kafka vs RabbitMQ vs SQS for a new feature — how do you decide in an interview?', md='''
| Need | Choose |
|---|---|
| High throughput event stream, replay, many independent consumers | Kafka |
| Ordering per key, event sourcing, stream processing | Kafka |
| Task queue, per-message routing, priorities, per-message ack/delay | RabbitMQ |
| Simple managed queue on AWS, low ops | SQS (FIFO for ordering) |
| Request/reply, small scale | RabbitMQ |

> Say the trade-off: Kafka keeps a log (consumers pull and can replay), RabbitMQ deletes a message once acked (broker pushes and routes).
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: The consumer reads the event, but the referenced row is not yet visible in the database (read-your-writes problem). Why and how do you fix it?', md='''
The producer published **before its DB transaction committed**, or the consumer reads from a lagging replica.

- Publish only after commit: use the **transactional outbox** or `@TransactionalEventListener(phase = AFTER_COMMIT)`.
- Put the needed data **in the event** (event-carried state) so the consumer does not need to read back.
- If reading a replica, read from the primary for this flow or retry with a short backoff.
'''),
    dict(topic='messaging', anim='kafka', q='Scenario: How do you test Kafka producers and consumers?', md='''
- Unit: test the handler method directly with a plain object; mock the repository.
- Integration: **Testcontainers Kafka** (or `@EmbeddedKafka`) to send a real record and assert on DB state with Awaitility.
- Test duplicates (send the same event twice), poison messages (DLT), and ordering for one key.
- Contract tests for the event schema (Schema Registry compatibility check in CI).

```java
@Testcontainers @SpringBootTest
class OrderConsumerIT {
  @Container static KafkaContainer kafka = new KafkaContainer(DockerImageName.parse("apache/kafka:3.8.0"));
  @Test void processesOnce() {
    template.send("orders", "o1", event); template.send("orders", "o1", event);
    await().untilAsserted(() -> assertThat(payments.countByOrderId("o1")).isEqualTo(1));
  }
}
```
'''),
]
