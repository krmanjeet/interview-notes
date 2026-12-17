"""Clear explanations for Kafka interview questions (attached to matching notes, or added)."""

ENTRIES = [

dict(topic='messaging', anim='kafka', q='What is Apache Kafka and why is it so fast?',
     aka=['What is Kafka?', 'Why is Kafka fast?'],
     md='''
**Kafka** is a distributed, durable **commit log**. Producers append events to **topics**; consumers read them at their own pace and can re-read them later. It is used for event-driven microservices, streaming pipelines, activity tracking and log aggregation.

### Why it handles millions of messages per second
- **Sequential disk writes:** every partition is an append-only file, and appending is about as fast as writing to memory.
- **OS page cache:** Kafka relies on the OS cache instead of its own heap, so there is little GC pressure.
- **Zero-copy:** `sendfile()` moves bytes from disk cache to the network socket without copying them into the JVM.
- **Batching + compression:** producers send batches (`batch.size`, `linger.ms`) compressed with lz4/zstd/snappy.
- **Partitions:** a topic is split into partitions on different brokers, so reads and writes scale horizontally.
- **Pull model:** consumers pull at their own speed; the broker does not track per-message acknowledgements, only an **offset** per group.

| Kafka | Traditional queue |
|---|---|
| Messages kept for a retention period (replayable) | Message deleted once consumed |
| Many consumer groups read the same data independently | One consumer gets each message |
| Ordering per partition | Ordering per queue |
'''),

dict(topic='messaging', q='What are topics, partitions, offsets and segments in Kafka?',
     md='''
- **Topic:** a named stream of events, e.g. `orders`.
- **Partition:** a topic is split into N ordered, append-only logs. The partition is the unit of **parallelism** (one consumer per partition in a group) and of **ordering** (order is only guaranteed inside one partition).
- **Offset:** the position of a record inside a partition (0, 1, 2...). A consumer group stores the **next offset to read** in the internal topic `__consumer_offsets`.
- **Segment:** each partition is stored on disk as segment files (e.g. 1 GB each). Retention deletes or compacts **whole old segments**.

**Which partition does a record go to?**
- With a key: `hash(key) % partitions` (same key -> same partition -> ordered).
- Without a key: the sticky partitioner fills a batch for one partition, then moves to another.

```java
producer.send(new ProducerRecord<>("orders", order.getCustomerId(), json)); // key = customerId
```
'''),

dict(topic='messaging', q='How does Kafka replication work (leader, followers, ISR, acks, min.insync.replicas)?',
     aka=['What is ISR in Kafka?', 'What is acks in Kafka?'],
     md='''
Every partition has one **leader** and some **followers** on other brokers (`replication.factor`, usually 3). Producers and consumers talk to the leader; followers copy from it.

- **ISR (in-sync replicas):** followers that are caught up with the leader (within `replica.lag.time.max.ms`). If the leader dies, a new leader is chosen **from the ISR**, so no acknowledged data is lost.
- **acks** (producer setting):

| acks | Waits for | Risk |
|---|---|---|
| `0` | nothing | can lose messages silently |
| `1` | leader only | lost if the leader dies before followers copy |
| `all` (`-1`) | all ISR replicas | safest, slightly slower |

- **min.insync.replicas** (topic/broker setting): with `acks=all`, a write fails with `NotEnoughReplicas` if fewer than this many replicas are in sync.

> **Production default for important data:** `replication.factor=3`, `min.insync.replicas=2`, `acks=all`, `enable.idempotence=true`. You can lose one broker and still write with no data loss.
'''),

dict(topic='messaging', q='What is an idempotent producer in Kafka?',
     aka=['How do Kafka producer retries create duplicates?'],
     md='''
When the producer retries after a network timeout, the first write may already have succeeded, so the broker would store the message **twice**. With **idempotence**, each producer gets a **producer id** and every record a **sequence number** per partition. The broker drops any record whose sequence number it has already written.

```properties
enable.idempotence=true          # default since Kafka 3.0
acks=all
retries=2147483647
max.in.flight.requests.per.connection=5   # order still kept with idempotence
```

- It gives **exactly-once writes per partition per producer session**, with no duplicates from retries.
- It does **not** dedupe across producer restarts or across your application logic. For that, use **transactions** (`transactional.id`) or an idempotent consumer.
'''),

dict(topic='messaging', q='How are offsets committed in Kafka (auto commit vs manual commit)?',
     aka=['Auto commit vs manual commit in Kafka'],
     md='''
The offset tells Kafka "this group has processed everything before this position".

| Mode | How | Risk |
|---|---|---|
| Auto commit (`enable.auto.commit=true`) | Committed every 5 s in the background | Crash after the commit but before processing -> **message lost**; crash before the commit -> **duplicate** |
| Manual, after processing (at-least-once) | `commitSync()` / Spring `AckMode.RECORD` or `BATCH` | Crash after processing but before the commit -> **duplicate** (so make the consumer idempotent) |
| Commit before processing (at-most-once) | commit, then process | Crash -> message **lost** |

```java
@KafkaListener(topics = "payments", groupId = "ledger")
public void onPayment(PaymentEvent e, Acknowledgment ack) {
    ledger.apply(e);         // idempotent (unique eventId)
    ack.acknowledge();       // spring.kafka.listener.ack-mode=manual
}
```

> **Interview line:** commit after processing and make processing idempotent. That gives "effectively once" without the cost of transactions.
'''),

dict(topic='messaging', q='What is the difference between retention and log compaction in Kafka?',
     aka=['What is log compaction in Kafka?'],
     md='''
| | Delete retention (`cleanup.policy=delete`) | Log compaction (`cleanup.policy=compact`) |
|---|---|---|
| Keeps | Everything newer than `retention.ms` / `retention.bytes` | The **latest value for every key** (forever) |
| Removes | Whole old segments | Older records with the same key |
| Delete a key | Not possible | Send a **tombstone** (key with `null` value) |
| Use for | Event streams (orders, clicks) | Current state: user profile, account balance, config, KTable changelog |

Example: compacted topic `customer-address`. After compaction, only the newest address per `customerId` remains, so a new service can rebuild its cache by reading the topic from the start.
'''),

dict(topic='messaging', q='What is ZooKeeper vs KRaft in Kafka?',
     aka=['What is the role of ZooKeeper in Kafka?'],
     md='''
Kafka needs a place to store **cluster metadata**: brokers, topics, partition leaders, ISR and configs.

- **ZooKeeper (old):** a separate cluster stored the metadata, and one broker acted as the **controller**. This meant two systems to run, and failover was slow with many partitions.
- **KRaft (Kafka Raft, production-ready since 3.3; ZooKeeper removed in 4.0):** a few Kafka nodes act as a **controller quorum** using the Raft protocol. Metadata is stored in an internal Kafka log, `__cluster_metadata`.

KRaft benefits: one system to deploy and secure, faster controller failover, and support for millions of partitions.
'''),

dict(topic='messaging', q='What happens if there are more consumers than partitions?',
     aka=['How many consumers can read one partition?'],
     md='''
Inside **one consumer group**, each partition is assigned to **exactly one** consumer. So:
- 6 partitions, 3 consumers -> 2 partitions each.
- 6 partitions, 6 consumers -> 1 each (maximum parallelism).
- 6 partitions, 8 consumers -> **2 consumers sit idle** (useful only as hot standby).

Different consumer groups are independent: the `billing` group and the `analytics` group both receive **every** message.

> To scale consumers beyond the partition count you must **add partitions** (this changes key-to-partition mapping, see ordering) or process records in parallel inside each consumer (e.g. a worker pool keyed by message key).
'''),

dict(topic='messaging', q='How do you preserve order in Kafka?',
     aka=['How do you guarantee event ordering?', 'Preserving account transaction order'],
     md='''
Kafka guarantees order **only inside one partition**. So:

1. **Use a key** for everything that must stay ordered: `orderId`, `accountId`. The same key always goes to the same partition.
2. **Producer:** `enable.idempotence=true` (keeps order even with retries and up to 5 in-flight requests).
3. **Consumer:** process one partition sequentially. If you parallelise inside the consumer, keep one queue per key.
4. **Don't change the partition count** of a keyed topic casually, because `hash(key) % N` changes and the same key moves to another partition.
5. **Retries:** a failed record sent to a retry topic is processed *after* later records. For strict ordering, use blocking retries or park the whole key.

```java
kafkaTemplate.send("account-txn", txn.accountId(), txn);  // key = accountId
```

> Ordering across different keys is not guaranteed and is usually not needed. If business logic must tolerate out-of-order events, add a version/sequence number to each event and ignore older versions.
'''),

dict(topic='messaging', q='What triggers consumer-group rebalancing?',
     aka=['Consumer groups partition assignment offsets and rebalancing'],
     md='''
A **rebalance** redistributes partitions among the consumers of a group. It is triggered when:
- a consumer **joins** (new instance, scale-up, deployment);
- a consumer **leaves** or crashes (no heartbeat within `session.timeout.ms`, default 45 s);
- a consumer is too slow: the gap between two `poll()` calls exceeds `max.poll.interval.ms` (default 5 min), so it is kicked out;
- **partitions are added** to a subscribed topic, or a new topic matches a regex subscription.

During an eager rebalance the **whole group stops** consuming. To reduce the pain:
- `partition.assignment.strategy=CooperativeStickyAssignor`: incremental, so only moved partitions pause.
- **Static membership** (`group.instance.id`): a restarting pod gets its partitions back without a rebalance.
- Keep processing per poll short: lower `max.poll.records`, or raise `max.poll.interval.ms`.
- Commit offsets in `onPartitionsRevoked` so the next owner does not reprocess.
'''),

dict(topic='messaging', q='When would you choose RabbitMQ over Kafka?',
     aka=['When would you use RabbitMQ instead of Kafka?', 'Kafka vs RabbitMQ'],
     md='''
| Need | Better choice |
|---|---|
| Replay history, event sourcing, stream processing, very high throughput | **Kafka** |
| Many independent consumers reading the same stream | **Kafka** |
| Classic task queue: each job done once by any worker | **RabbitMQ** |
| Complex routing (topic/header exchanges), per-message priority, delays, TTL | **RabbitMQ** |
| Per-message acknowledgement and redelivery, low latency at small scale | **RabbitMQ** |
| Request/reply (RPC) patterns | **RabbitMQ** |

**Mental model:** Kafka is a **log** (data stays and consumers move an offset). RabbitMQ is a **broker that pushes messages** (a message is removed once acknowledged).

Example: use **Kafka** for `order-events` consumed by billing, shipping and analytics. Use **RabbitMQ** for "generate this PDF invoice" jobs spread across 10 workers.
'''),

dict(topic='messaging', q='What does exactly-once mean in Kafka?',
     aka=['What is the fallacy of exactly-once processing?', 'Delivery semantics in Kafka'],
     md='''
| Semantics | Meaning | How |
|---|---|---|
| At-most-once | never duplicated, may be lost | commit offset before processing |
| At-least-once | never lost, may be duplicated | commit after processing (the default choice) |
| Exactly-once (EOS) | each record affects the output once | idempotent producer + **transactions** + `isolation.level=read_committed` |

Kafka's exactly-once covers **read from Kafka -> process -> write to Kafka**. The consumed offsets and the produced records commit in **one transaction** (this is what Kafka Streams uses with `processing.guarantee=exactly_once_v2`).

**It does not cover external side effects.** If your consumer writes to Postgres or calls a payment API, Kafka cannot roll that back. There you need **at-least-once + an idempotent consumer** (a unique event id stored with the business change in the same DB transaction).

> **Interview line:** "Exactly-once delivery" across systems does not exist; what we build is *at-least-once delivery + idempotent processing = effectively-once*.
'''),

dict(topic='messaging', q='How do you handle poison messages?',
     aka=['What is a poison message?', 'How do you safely replay DLQ messages?', 'Poison message flow'],
     md='''
A **poison message** is a record that fails **every** time it is processed (bad JSON, missing field, a bug). Because the consumer retries it forever, the whole partition stops behind it.

### Handling it
1. Separate **retryable** errors (timeout, 503, deadlock) from **non-retryable** ones (deserialization, validation).
2. Retry retryable errors a few times with **backoff**.
3. Then publish the record to a **dead-letter topic** (DLT) with error headers, commit the offset and move on.
4. Alert on DLT growth; fix the bug or data, then **replay** from the DLT.

```java
@Bean
DefaultErrorHandler errorHandler(KafkaTemplate<Object, Object> t) {
    var recoverer = new DeadLetterPublishingRecoverer(t);           // -> orders.DLT
    var handler = new DefaultErrorHandler(recoverer, new ExponentialBackOff(1_000, 2.0));
    handler.addNotRetryableExceptions(DeserializationException.class, ValidationException.class);
    return handler;
}
```

**Safe DLQ replay:** the consumer must be idempotent; replay at a controlled rate; keep the original key so ordering per key is preserved; and record what was replayed.
'''),

dict(topic='messaging', q='Why not save an order and directly publish to Kafka?',
     aka=['What is the dual-write problem?'],
     md='''
`save(order)` and `kafka.send(event)` are **two different systems** with no shared transaction (the **dual-write problem**):
- DB commit succeeds, then the send fails or the app crashes -> the order exists but **no event** (downstream never knows).
- Send succeeds, then the DB transaction rolls back -> an event for an order that **does not exist**.

Retrying, or sending inside `@Transactional`, does not fix it, because the two still commit separately.

**Fix: Transactional Outbox.** Write the order **and** an `outbox` row in the **same DB transaction**. A relay (a poller, or CDC with Debezium) reads the outbox and publishes to Kafka, retrying until it succeeds.

```java
@Transactional
public void placeOrder(Order o) {
    orderRepo.save(o);
    outboxRepo.save(new OutboxEvent(UUID.randomUUID(), "Order", o.getId(), "OrderPlaced", toJson(o)));
}   // both rows commit or neither does
```
'''),

dict(topic='messaging', q='Does the Outbox guarantee exactly-once delivery?',
     md='''
**No. It guarantees at-least-once.** The outbox guarantees the event is **never lost** (it is committed with the business data), but the relay can publish it **twice**:

- The relay publishes the event, then crashes before marking the outbox row as sent, so it publishes it again after restart.
- CDC connectors can re-send after a restart from an older position.

So consumers must be **idempotent**: every event carries a unique `eventId`, and the consumer stores processed ids (an inbox table with a unique constraint) in the same transaction as its own change.

```sql
INSERT INTO processed_event(event_id) VALUES (:id)   -- unique key; duplicate -> skip
```
'''),

dict(topic='messaging', q='Scenario: Relay crashes after Kafka acknowledges publication.',
     md='''
**What happens:** the event is in Kafka, but the outbox row is still marked `NEW`. After restart, the relay publishes it **again**, so there is a duplicate.

**Why that is acceptable:** the outbox pattern is at-least-once by design. Losing the event would be the real bug.

**Make it harmless:**
1. Every event has a stable `eventId` (generated when the outbox row is written, not at publish time).
2. Consumers dedupe on `eventId` (an inbox table or a unique constraint).
3. Optionally, enable the idempotent producer so retries *within one session* do not duplicate.
4. Mark rows as sent in small batches and keep the relay single-active per partition of the outbox (e.g. `SELECT ... FOR UPDATE SKIP LOCKED`).
'''),

dict(topic='messaging', q='Outbox vs Kafka transactions?',
     md='''
| | Transactional Outbox | Kafka transactions |
|---|---|---|
| Problem solved | DB write + event publish atomically | Several Kafka writes + offset commit atomically |
| Covers a database? | **Yes** (event row in the same DB transaction) | **No**, Kafka only |
| Typical use | Service saves an order and emits `OrderPlaced` | Consume -> transform -> produce pipelines, Kafka Streams |
| Delivery | At-least-once, so consumers dedupe | Exactly-once inside Kafka |

They solve **different** problems and are often used together: the outbox for the DB-to-Kafka hop, and Kafka transactions inside stream processing.
'''),

dict(topic='messaging', q='What is consumer lag?',
     aka=['Exercise 8 Debug consumer lag'],
     md='''
**Consumer lag** = latest offset in the partition (log-end offset) **minus** the group's committed offset. It is the number of messages waiting to be processed. Growing lag means consumers are slower than producers.

**How to see it:** `kafka-consumer-groups.sh --describe --group billing`, Burrow, or the `records-lag-max` metric in Grafana.

**Common causes and fixes**
| Cause | Fix |
|---|---|
| Slow processing (DB/HTTP call per record) | Batch writes, async I/O, cache, tune queries |
| Too few consumers | Add consumers, up to the partition count |
| Too few partitions | Add partitions (careful with keyed ordering) |
| Hot partition (one key gets most traffic) | Better key, or split that key |
| Frequent rebalances | Cooperative assignor, static membership, shorter processing per poll |
| Retries blocking the partition | Non-blocking retry topics + DLT |

Alert on **lag that keeps growing** or on time-lag ("oldest unprocessed message is 5 min old"), not on one spike.
'''),

dict(topic='messaging', q='How do you size a Kafka topic?',
     aka=['How do you choose the number of partitions?'],
     md='''
**Partitions = max(target throughput / throughput per partition, number of consumers you need)**, plus headroom.

Example: 20 MB/s peak; one consumer instance handles about 2 MB/s, so you need at least 10 partitions. Plan 2-3x growth and pick **24-30**.

Things to consider:
- **Consumers:** max parallelism in a group = partition count.
- **Ordering:** adding partitions later remaps keys, so size for growth up front.
- **Too many partitions** cost more open files, slower failover and longer rebalances. Hundreds per topic are fine; avoid thousands without a reason.
- **Replication factor 3**, `min.insync.replicas=2`.
- **Retention** = how long consumers might be down or need replay (e.g. 7 days). Disk = throughput x retention x replication factor.
'''),

dict(topic='messaging', q='How do you handle a slow consumer?',
     aka=['Processing one lakh Kafka messages per second'],
     md='''
1. **Measure** where the time goes: per-record latency, DB time, external calls, GC.
2. **Process in batches:** a batch listener with bulk DB inserts instead of one insert per record.
3. **Scale out:** more consumer instances (up to the partition count) and `concurrency` in Spring Kafka.
4. **Parallelise inside the consumer** per key (e.g. Confluent Parallel Consumer) when the partition count cannot grow.
5. **Move slow side work** (emails, reports) to another topic or async workers.
6. **Tune fetching:** `max.poll.records`, `fetch.min.bytes`, `fetch.max.wait.ms`. Keep each poll loop well under `max.poll.interval.ms` to avoid being kicked out.
7. **Don't block on retries:** use retry topics/DLT.

```java
@KafkaListener(topics = "events", concurrency = "6", batch = "true")
public void onBatch(List<Event> events) { repo.saveAll(map(events)); }
```
'''),

dict(topic='messaging', q='How do you handle a hot Kafka partition?',
     md='''
A **hot partition** gets far more traffic than the others, usually because one key (a big merchant, a celebrity user) dominates. One consumer is overloaded while the others are idle.

Fixes:
- **Better key:** use a more granular key (e.g. `merchantId + storeId`) if ordering is only needed at that level.
- **Key salting:** `merchantId + "-" + (n % 8)` spreads one key over 8 partitions. You lose strict ordering across the salts, so re-order downstream if needed.
- **A dedicated topic** for the very large tenant.
- **Faster processing** for that key (batching, caching).
- **Monitor** bytes-in per partition to spot skew early.
'''),

dict(topic='messaging', q='Write a Kafka consumer that handles duplicates.',
     aka=['How do you handle duplicate messages?', 'Idempotent consumer boundary', 'Idempotent consumer with inbox table'],
     md='''
At-least-once delivery means the same event can arrive twice, so the consumer must be **idempotent**. Store the event id in the **same DB transaction** as the business change; a unique constraint rejects the second attempt.

```java
@Component
@RequiredArgsConstructor
class PaymentConsumer {
    private final ProcessedEventRepo processed;   // table processed_event(event_id PK)
    private final LedgerService ledger;

    @KafkaListener(topics = "payments", groupId = "ledger")
    @Transactional
    public void on(PaymentEvent e) {
        if (processed.existsById(e.eventId())) return;       // fast path
        ledger.credit(e.accountId(), e.amount());
        processed.save(new ProcessedEvent(e.eventId()));      // PK violation on a race -> tx rolls back
    }
}
```

Other ways to be idempotent:
- **Natural idempotency:** `UPDATE order SET status='PAID' WHERE id=? AND status='PENDING'`.
- **Upserts** keyed by business id.
- **Version checks:** ignore an event whose version is lower than or equal to the stored version.
'''),

dict(topic='messaging', q='How do you evolve event schemas in Kafka (Schema Registry)?',
     aka=['How do you evolve event schemas?'],
     md='''
Producers and consumers are deployed independently, so an event's format must change **without breaking** old readers.

**Rules for backward-compatible changes**
- Add **optional** fields with defaults. Never remove or rename a required field.
- Never change a field's type or meaning; add a new field instead.
- Consumers ignore unknown fields (Jackson: `FAIL_ON_UNKNOWN_PROPERTIES=false`).
- For a breaking change, publish a **new event type or topic version** (`order-events.v2`) and run both during migration.

**Schema Registry** (Avro/Protobuf/JSON Schema) stores every version and **rejects** an incompatible schema at publish time. Messages carry only a schema id, not the full schema.

| Compatibility mode | Who upgrades first |
|---|---|
| BACKWARD (default) | Consumers can read old data, so upgrade **consumers** first |
| FORWARD | Old consumers can read new data, so upgrade **producers** first |
| FULL | Both orders are safe |
'''),

dict(topic='messaging', q='What is Kafka Streams and how is it different from a normal consumer?',
     md='''
**Kafka Streams** is a Java library (no separate cluster) for **stateful stream processing**: filter, map, join, aggregate and window over topics.

| Plain consumer | Kafka Streams |
|---|---|
| You write the poll loop, offsets and state store | DSL: `stream().filter().groupByKey().count()` |
| State must live in an external DB | Local RocksDB state stores, backed up to changelog topics |
| Exactly-once is up to you | `processing.guarantee=exactly_once_v2` |
| Joins/windows by hand | Built in: KStream-KTable joins, tumbling/hopping windows |

```java
builder.stream("payments", Consumed.with(Serdes.String(), paymentSerde))
       .filter((k, p) -> p.amount().compareTo(LIMIT) > 0)
       .groupByKey()
       .windowedBy(TimeWindows.ofSizeWithNoGrace(Duration.ofMinutes(1)))
       .count()
       .toStream()
       .filter((k, n) -> n > 5)
       .to("fraud-alerts");
```
Use it for real-time aggregations, fraud detection and enrichment. For simple "consume and save to DB" logic, a plain `@KafkaListener` is enough.
'''),

dict(topic='messaging', q='Producer sends but consumer receives nothing',
     md='''
Check these in order:
1. **Same topic and cluster?** Check for typos, the environment and `bootstrap.servers`.
2. **auto.offset.reset:** a *new* group with the default `latest` only sees messages sent **after** it joined. Set `earliest` for testing.
3. **Group already committed** past those offsets? Check with `kafka-consumer-groups --describe`.
4. **Did the send actually succeed?** `send()` is async, so check the returned future or callback for errors (auth, serialization, `NotEnoughReplicas`).
5. **Serialization mismatch:** the consumer fails to deserialize and the error handler skips or loops. Check the logs and the DLT.
6. **Transactions:** with `read_committed`, records from a transaction that was never committed are invisible.
7. **More consumers than partitions:** this instance may be idle.
8. **Network/ACL:** the consumer has no `READ` ACL on the topic or group.
'''),

dict(topic='messaging', q='Adding Kafka partitions breaks customer ordering',
     md='''
**Why:** the partition is `hash(key) % numPartitions`. Going from 6 to 12 partitions sends many keys to a **new partition**. New events for customer C1 go to partition 9 while older, unprocessed ones are still in partition 3, so a consumer may process them **out of order**.

**How to avoid or handle it**
- Size partitions for future growth up front, so you rarely add any.
- If you must grow: create a **new topic** with more partitions, **pause** producers (or dual-write), let consumers drain the old topic completely, then switch.
- Make consumers tolerant: carry a **sequence/version** per key and ignore or park older events.
- Never add partitions to a keyed topic during peak traffic without a plan.
'''),

dict(topic='messaging', q='Consumer crash after processing but before offset commit',
     md='''
**What happens:** the offset was not committed, so after restart (or after the rebalance moves the partition) the record is delivered **again**. This is normal at-least-once behaviour.

**Fix: make the side effect idempotent.**
- Store `eventId` in a processed-events table in the **same DB transaction** as the business update. A duplicate violates the unique key and is skipped.
- Or make the update naturally idempotent: `UPDATE payment SET status='CAPTURED' WHERE id=? AND status='AUTHORIZED'`.
- For external calls (payment gateway), pass an **idempotency key** derived from the event id so the provider does not charge twice.

Do **not** "fix" it by committing before processing; that trades duplicates for **lost** messages.
'''),
]
