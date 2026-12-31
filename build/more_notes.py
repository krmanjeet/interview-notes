"""Questions from three documents added in December 2026: Kafka, React, and REST API / HTTP methods.
ITEMS are new questions. UPDATES give a question that was already on the site a fuller answer on top
(q must be its exact title). Questions the site already answered well were left out."""

ITEMS = [
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='Why do we use Kafka?', md=r'''
Kafka is used for asynchronous communication between services, event-driven architecture, real-time data pipelines, log aggregation, data synchronization and high-volume event processing.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is a message / record in Kafka?', md=r'''
A record is the unit of data stored in Kafka. It can contain a key, value, timestamp, headers and offset. The key can influence partition selection; the value contains the payload.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='Does Kafka delete messages after consumption?', md=r'''
No. Kafka normally retains records according to topic retention or compaction settings, not according to whether a consumer has read them.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is an event schema, and what does a Schema Registry do?', md=r'''
A schema defines a record's structure and data types. Schema Registry products can manage schema versions and compatibility, commonly for Avro, Protobuf or JSON Schema.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='Can two consumers in the same group consume the same partition simultaneously?', md=r'''
No. A partition is assigned to at most one active consumer in a consumer group at a time. Different consumer groups can independently read the same partition.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is a partition key in Kafka?', md=r'''
A key helps determine the partition for a record. With the default keyed partitioning behavior, records with the same key are generally routed to the same partition, preserving per-key partition order while the mapping remains stable.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is poll() vs commit() in a Kafka consumer?', md=r'''
`poll()` fetches records and drives consumer progress. `commit()` stores the consumer group's progress so it can resume from that position after restart or reassignment.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What are Kafka Headers?', md=r'''
Headers are key-value metadata attached to a record. They can carry correlation IDs, trace context, event type or source metadata without changing the payload.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is a dead letter topic (DLT / DLQ) in Kafka?', md=r'''
A DLQ or DLT is a separate destination for records that cannot be processed successfully after the configured recovery policy. It supports investigation and controlled replay.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='Retry vs dead letter topic in Kafka?', md=r'''
Retry attempts processing again, often for transient failures. A DLQ/DLT stores records after retry exhaustion or when the error is considered non-retryable.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is isolation.level in Kafka?', md=r'''
`read_uncommitted` allows reading uncommitted transactional records as well as committed ones. `read_committed` returns only committed transactional records.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='Idempotency vs exactly-once in Kafka?', md=r'''
Idempotency means repeating an operation has the same intended business effect. Exactly-once is a processing guarantee within a defined system boundary. Idempotency is a common way to make external side effects safe under at-least-once delivery.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is unclean leader election in Kafka?', md=r'''
It permits an out-of-sync replica to become leader when no in-sync replica is available. It may restore availability but can lose records that were not replicated to that replica.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What are the Kafka consumer partition assignment strategies?', md=r'''
Common assignors include Range, RoundRobin, Sticky and CooperativeSticky. They determine how partitions are distributed; cooperative assignment can reduce disruptive full revocations during rebalances.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is static membership in a Kafka consumer group?', md=r'''
Static membership uses a stable `group.instance.id` so a restarting consumer can retain its identity and may avoid unnecessary rebalances during short restarts.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is Kafka Connect?', md=r'''
Kafka Connect is a framework for moving data between Kafka and external systems. Source connectors bring data into Kafka; sink connectors export data from Kafka.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is CDC (Change Data Capture) in Kafka?', md=r'''
Change Data Capture captures database changes such as inserts, updates and deletes and publishes them as events. Debezium is a commonly used CDC platform.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is a tombstone message in Kafka?', md=r'''
A tombstone is a record with a key and a null value. In a compacted topic, it marks that key for deletion during compaction.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is producer compression in Kafka?', md=r'''
Compression reduces network and storage use. Common codecs include gzip, snappy, lz4 and zstd. The best choice depends on CPU, compression ratio and latency requirements.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How would you design Kafka for a high-volume e-commerce application?', md=r'''
Start with volume, throughput, payload size, latency, ordering and retention requirements. Design broker capacity, partition count and replication. Use business keys such as orderId, reliable producer settings, consumer groups, idempotent processing, retry/DLT handling, monitoring and capacity planning.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do you handle message failures in Kafka?', md=r'''
Classify failures as transient or permanent. Retry transient failures with bounded backoff. Route exhausted or non-retryable failures to a DLT with the original record, exception details and correlation metadata. Fix the root cause before replay.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do you ensure no message loss in Kafka?', md=r'''
Use durable producer settings such as `acks=all` and idempotence, suitable replication and `min.insync.replicas`, and commit consumer offsets only after successful processing. For database updates and event publishing, use an outbox. No single setting guarantees zero loss in every failure scenario.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What happens if all Kafka brokers go down?', md=r'''
The cluster cannot serve produce/consume requests. Data may remain on disk, but recovery requires restoring brokers and the controller quorum. Check storage, network, broker logs and quorum health before restoring service.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What if a producer sends a record but never receives the acknowledgment?', md=r'''
The producer cannot know whether the broker stored the record. A retry may duplicate the write unless producer idempotence is enabled. Handle delivery timeouts and errors explicitly.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do you migrate between Kafka clusters?', md=r'''
Inventory topics, partitions, configs, ACLs, schemas, consumer groups and offset requirements. Choose a replication and cutover approach, validate data and offsets, coordinate producers/consumers, monitor and retain rollback options.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do you handle dependent events in Kafka?', md=r'''
Partition by the business entity key and process sequentially where order matters. Allow parallelism across independent entities. Use sequence numbers or version checks if events can arrive late from external sources.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do you integrate Kafka with Spring Boot?', md=r'''
Use Spring for Apache Kafka. `KafkaTemplate` publishes records; `@KafkaListener` consumes records. ProducerFactory, ConsumerFactory and listener container factories configure the underlying clients and listener behavior.

| Component | Purpose |
|---|---|
| `KafkaTemplate` | Publishes records. |
| `@KafkaListener` | Declares a consumer listener. |
| ProducerFactory | Creates/configures producer instances. |
| ConsumerFactory | Creates/configures consumer instances. |
| ConcurrentKafkaListenerContainerFactory | Configures listener containers and concurrency. |
| `@EnableKafka` | Enables annotation-driven listener processing where needed. |
| Acknowledgment | Allows manual acknowledgment in supported modes. |
| DefaultErrorHandler | Handles listener exceptions and retry/recovery. |
| DeadLetterPublishingRecoverer | Publishes recovered/failed records to a dead-letter topic. |
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do you publish a Kafka message using Spring Boot?', md=r'''
Inject `KafkaTemplate` and call send(topic, key, value). The send operation is asynchronous and returns a future/result that should be observed when delivery confirmation matters.

```java
kafkaTemplate.send("order-topic", orderId, orderEvent);
```
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do you consume Kafka messages using Spring Boot?', md=r'''
Declare a listener method with `@KafkaListener` and configure its topic and group ID.

```java
@KafkaListener(topics = "order-topic", groupId = "order-group")
public void consume(String message) {
    process(message);
}
```
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do you send a Java object instead of a String to Kafka?', md=r'''
Use a JSON serializer on the producer and a matching JSON deserializer on the consumer. Configure trusted packages/type mappings carefully and validate schema compatibility.

```properties
spring.kafka.producer.value-serializer=org.springframework.kafka.support.serializer.JsonSerializer
spring.kafka.consumer.value-deserializer=org.springframework.kafka.support.serializer.JsonDeserializer
```
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='KafkaTemplate.send() vs @KafkaListener?', md=r'''
`KafkaTemplate` is used to publish records; `@KafkaListener` declares a method that receives records from Kafka.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='What is @RetryableTopic in Spring Kafka?', md=r'''
It enables non-blocking retry-topic patterns. Failed records are forwarded to retry topics and eventually a DLT. Consider ordering implications and configure topic naming, attempts and backoff.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='Blocking vs non-blocking retry in Spring Kafka?', md=r'''
Blocking retry keeps retrying on the listener processing path and can delay later records on that partition. Non-blocking retry forwards records to retry topics so main-topic processing can continue, but ordering may change.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do you handle exceptions in @KafkaListener?', md=r'''
Use Spring Kafka error handlers, classify retryable and non-retryable exceptions, configure bounded backoff and route exhausted failures to a DLT. Log correlation IDs and enough context to investigate.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do you implement manual acknowledgment in Spring Kafka?', md=r'''
Use an acknowledgment parameter with a manual acknowledgment mode configured on the listener container. Acknowledge only after the required processing succeeds.

```java
@KafkaListener(topics = "order-topic", groupId = "order-group")
public void consume(String message, Acknowledgment ack) {
    processOrder(message);
    ack.acknowledge();
}
```
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='Embedded Kafka vs Testcontainers?', md=r'''
Embedded Kafka is convenient for focused tests. Testcontainers runs a real Kafka container and is often closer to production infrastructure, though it requires container support and more setup.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do you implement message tracing across Kafka services?', md=r'''
Propagate correlation IDs and trace context in Kafka headers. Use distributed tracing instrumentation such as OpenTelemetry or Micrometer Tracing to connect spans across services.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='One Kafka consumer is slow while others are idle. Why?', md=r'''
Possible causes include uneven partition assignment, hot partitions, a slow downstream dependency, insufficient partitions or uneven processing cost. Inspect per-partition lag and processing time.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='A downstream service is unavailable for 30 minutes. How does your Kafka consumer handle it?', md=r'''
Avoid unlimited rapid retries. Use delayed retry topics or a durable retry mechanism with backoff, bounded attempts and DLT/recovery. Monitor backlog and replay in a controlled way when the dependency recovers.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='Kafka configuration cheat sheet: producer, consumer and broker settings', md=r'''
### Producer
| Property | Purpose / notes |
|---|---|
| `bootstrap.servers` | Initial broker addresses used by the client to discover the cluster. |
| `key.serializer` | Serializes record keys. |
| `value.serializer` | Serializes record values. |
| acks | Acknowledgment level: 0, 1 or all. |
| retries | Retry behavior for retriable send failures; coordinate with delivery timeout and idempotence. |
| `enable.idempotence` | Enables idempotent producer behavior. |
| `batch.size` | Target batch size per partition. |
| `linger.ms` | Maximum batching delay before sending, subject to other conditions. |
| `compression.type` | Compression codec such as gzip, snappy, lz4 or zstd. |
| `delivery.timeout.ms` | Upper bound for delivery completion including retries. |

### Consumer
| Property | Purpose / notes |
|---|---|
| `group.id` | Consumer group identity. |
| `enable.auto.commit` | Enables periodic automatic offset commits. |
| `auto.offset.reset` | Initial position when no valid committed offset exists. |
| `max.poll.records` | Maximum records returned by one poll. |
| `max.poll.interval.ms` | Maximum allowed time between poll calls. |
| `session.timeout.ms` | Heartbeat-based failure detection timeout. |
| `heartbeat.interval.ms` | Heartbeat frequency. |
| `fetch.min.bytes` | Minimum data size the broker should try to return for a fetch. |
| `fetch.max.wait.ms` | Maximum wait for fetch data to accumulate. |

### Broker and topic
| Property | Purpose / notes |
|---|---|
| `broker.id` / `node.id` | Broker or KRaft node identity, depending on deployment mode. |
| `log.dirs` | Kafka data storage directories. |
| `num.partitions` | Default partition count for newly created topics where applicable. |
| `default.replication.factor` | Default replication factor for auto-created topics where applicable. |
| `min.insync.replicas` | Minimum ISR required for `acks=all` writes. |
| `retention.ms` / `log.retention.hours` | Time-based retention configuration; exact property depends on scope and version. |
| `segment.bytes` | Target log segment size. |
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is React and when would you use it?', md=r'''
React is a JavaScript library for building user interfaces from reusable components. You describe the UI for the current props and state, and React coordinates updates when those inputs change. It is useful for interactive screens such as search pages, dashboards, forms and administration portals.

> **Interview point:** Explain component reuse, declarative rendering and one way data flow. React needs other tools for routing, data fetching and application delivery.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What does declarative rendering mean in React?', md=r'''
Declarative code describes the result: show a loading indicator when status is loading, otherwise show the data. Imperative code describes individual DOM operations such as finding a node and replacing its text. In React, state drives the JSX output, so application behavior is easier to reason about from the data.

> **Interview point:** Let React own the DOM inside its component tree; isolate necessary manual DOM work behind refs and effects.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is JSX and how is it different from HTML?', md=r'''
JSX is JavaScript syntax for describing elements. A build tool transforms it into calls to the JSX runtime; browsers do not execute JSX directly. Use className, camelCase event names, closed tags and curly braces for expressions. JSX is optional and does not make JavaScript type safe.

```jsx
function Greeting({ name }) {
  return <h1 className="title">Hello, {name}</h1>;
}
```

> **Interview point:** The expression {`user.name`} renders data. A statement such as if belongs outside JSX, or you can use a ternary expression.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is the difference between a React element and a component?', md=r'''
A component is a function or class that defines reusable UI behavior. An element is the description created by JSX, such as <Profile name="Manjeet" />. A browser DOM node is the actual rendered object. Creating an element does not immediately create or update a DOM node.

> **Interview point:** Keep component definitions outside other component functions so their identity stays stable across renders.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What are props in React, and are they mutable?', md=r'''
Props are inputs passed from a parent to a component, including values, callbacks and children. Treat them as read only snapshots. A child requests changes through a callback, while the owning component updates state and supplies new props. Mutating a prop can affect shared objects and break predictable updates.

> **Interview point:** Use an explicit callback contract such as onSelect(id) rather than changing a parent object inside a child.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is the children prop, and how does composition work?', md=r'''
The children prop represents content placed between a component opening and closing tag. Composition lets a reusable layout accept different content without hard coding every screen. A dialog can accept a title, content and actions while retaining consistent layout and behavior. A higher order component takes a component and returns an enhanced one; a render prop passes a function that produces UI. Hooks often replace reusable logic from these patterns, while composition still defines the UI structure.

```jsx
function Panel({ title, children }) {
  return <section><h2>{title}</h2>{children}</section>;
}

// Usage: <Panel title="Profile"><p>Java developer</p></Panel>
```

> **Interview point:** Prefer small components with clear responsibilities over a huge component controlled by dozens of boolean props. Hooks reuse logic and do not eliminate the need to compose components.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What are React fragments, and when do they need a key?', md=r'''
A fragment groups sibling elements without adding an extra DOM wrapper. The shorthand <>...</> is useful for ordinary grouping. When returning several elements per list item, use an explicit <Fragment key={id}> because the shorthand cannot receive a key. Removing unnecessary wrappers can also preserve valid table markup.

> **Interview point:** A fragment is not an HTML element and cannot act as a normal layout container for CSS.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How does conditional rendering work in React?', md=r'''
Use ordinary JavaScript: an early return, a ternary expression, or &&. Return null to render nothing. A common bug is {`items.length` && <List />}: when length is zero, the expression produces 0 and React can display it. Use `items.length` > 0 instead.

```jsx
function Results({ items, loading }) {
  if (loading) return <p>Loading...</p>;
  return items.length > 0 ? <ul>{items.map(item =>
    <li key={item.id}>{item.name}</li>)}</ul> : <p>No results</p>;
}
```

> **Interview point:** Calling Hooks conditionally is a separate issue; keep Hook calls before conditional returns.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='When is an array index acceptable as a React key?', md=r'''
An index can be acceptable for a genuinely static list whose items are never inserted, removed or reordered and whose identity does not need to persist. It is risky for editable lists, sorted tables and filtered results because the same index may refer to a different item on the next render.

> **Interview point:** Describe the failure: after deleting the first row, another row may inherit its local input state.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is the virtual DOM and what is reconciliation?', md=r'''
Virtual DOM is a common term for React element descriptions held in memory. Reconciliation compares the next tree with the previous one and determines which component identities and DOM output can be reused. Element type, position and keys matter. React does not simply replace the entire browser DOM on every update.

> **Interview point:** Do not claim that a virtual DOM is always faster than direct DOM code; performance depends on the actual workload.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What are the render and commit phases in React?', md=r'''
During rendering, React calls components to calculate the next UI. During commit, it applies changes to the DOM and updates refs. The browser then paints. Concurrent rendering can restart or discard a render, so render code must avoid observable side effects. A component render does not necessarily imply a DOM change.

> **Interview point:** Network requests, subscriptions and timers do not belong in the render function.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do React events work?', md=r'''
Pass a function to an event prop such as onClick; React calls it when the event occurs. React event objects expose a consistent interface around browser events. preventDefault stops a browser default action, while stopPropagation stops propagation to ancestor handlers. These solve different problems.

```jsx
function SaveButton({ save }) {
  return <button type="button" onClick={() => save(42)}>
    Save employee
  </button>;
}
```

> **Interview point:** onClick={`save()`} calls save during rendering; use onClick={save} or a wrapper. For web React 17 and later, event pooling is no longer the old constraint.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What JavaScript concepts should a React developer know?', md=r'''
Know closures, lexical scope, destructuring, spread syntax, modules, promises, async and await, immutable array operations, optional chaining and reference equality. Closures explain stale state in timers; reference equality explains memoization behavior; promises explain request sequencing. These concepts often matter more than remembering Hook signatures.

> **Interview point:** Explain that {...object} is a shallow copy. Nested references still point to the same nested objects.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='Why does React state behave like a snapshot?', md=r'''
Each render receives its own state values and creates handlers that capture those values. Calling a setter schedules another render; it does not rewrite the variable inside the running handler. Therefore logging count immediately after setCount(count + 1) prints the count from the current render.

```jsx
// Inside a component, when count is 0:
function handleClick() {
  setCount(count + 1);
  console.log(count); // 0 from this render
}
```

> **Interview point:** A setter is not a Promise, and awaiting it does not wait for the next render.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='When should you use a functional state update in React?', md=r'''
Use an updater when the next value depends on the pending previous value, especially for repeated updates or callbacks that run later. React passes the pending value to each updater in sequence. Updaters must be pure: calculate the next state without sending requests or modifying outside variables.

```jsx
function addThree() {
  setCount(c => c + 1);
  setCount(c => c + 1);
  setCount(c => c + 1);
}
```

> **Interview point:** Three setCount(count + 1) calls usually add one; three setCount(c => c + 1) calls add three.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is automatic batching in React?', md=r'''
Batching combines multiple state updates into fewer renders. React 18 modern roots extend automatic batching to updates from sources such as promises and timers as well as React events. It does not mean all updates everywhere become one render, or that separate intentional user interactions lose their boundaries.

> **Interview point:** Use functional updates for dependent values. flushSync is an exceptional integration tool, not the normal way to read new state.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do you update an object in React state?', md=r'''
Create a new object instead of mutating the previous one. Copy each level along the changed path, then replace only the changed values. React uses reference identity when deciding whether a value has changed. A shallow spread of the root is insufficient if you then mutate a nested object shared with the old state.

```jsx
setEmployee(previous => ({
  ...previous,
  address: { ...previous.address, city: "Pune" }
}));
```

> **Interview point:** For deeply nested business state, consider a flatter data model or an immutable update helper.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do you add, update and delete array items in React state?', md=r'''
Use spread or concat to add, map to replace an item, and filter to remove an item. Copy an array before sorting because sort mutates it. Copy the modified object as well: a new array containing the same mutated objects still violates immutable state handling.

```jsx
setUsers(previous => previous.map(user =>
  user.id === id ? { ...user, active: true } : user
));
setUsers(previous => previous.filter(user => user.id !== id));
const sorted = [...users].sort((a, b) => a.name.localeCompare(b.name));
```

> **Interview point:** Use a stable business ID for updates and keys, rather than assuming the displayed row index is the item ID.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is lifting state up in React?', md=r'''
When siblings need the same changing value, move ownership to their nearest common parent. Pass the value down and expose callbacks that request changes. This establishes one source of truth: a filter input and a results list read the same selected category instead of keeping independent copies.

> **Interview point:** Do not lift every state value to the root. Keep independent state close to where it is used.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do parent and child components communicate in React?', md=r'''
A parent passes values and callbacks through props. A child calls a callback such as onSave(updatedEmployee). Siblings communicate through their common owner or a shared store. Refs are useful for imperative operations such as focus, but ordinary business data should use props and state.

> **Interview point:** Define callback payloads clearly. onSave(id, changes) is easier to review than passing an arbitrary event deep through the tree.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is prop drilling and when should you use Context?', md=r'''
Prop drilling passes data through components that do not otherwise need it. First consider composition or moving state closer to the relevant subtree. Context is useful for broadly needed values such as theme, locale or session information. It supplies values through the tree without every layer accepting a prop.

> **Interview point:** Context is a delivery mechanism, not automatically a complete state management system.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do you handle several form fields in React?', md=r'''
Give each input a name and update the corresponding field. Text inputs use `event.target.value`; checkboxes use `event.target.checked`. Keep the draft separate from submission status and server validation errors. For larger forms, track touched fields and consider a form library after understanding the underlying behavior.

```jsx
function handleChange(event) {
  const { name, type, value, checked } = event.target;
  setForm(previous => ({
    ...previous, [name]: type === "checkbox" ? checked : value
  }));
}
```

> **Interview point:** Do not coerce all inputs to strings. Numbers need a defined empty value and conversion strategy.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is derived state, and why can duplicating it cause bugs?', md=r'''
Derived data can be calculated from existing props or state, such as a filtered list, cart total or full name. Storing it separately requires keeping multiple values synchronized and often creates unnecessary effects. Calculate it during rendering; memoize only when the calculation is measurably expensive.

```jsx
const total = cart.reduce((sum, item) =>
  sum + item.price * item.quantity, 0
);

const visible = users.filter(user => user.name.includes(query));
```

> **Interview point:** Store the inputs to a calculation, not every calculated output.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='When does React preserve or reset component state?', md=r'''
React associates state with a component type at a position in the tree, including its key. Re rendering that identity preserves state. Removing it, changing its type, or changing its key can reset it. A changing key is useful when an employee editor should reset its draft for a different employee.

```jsx
// Change employee.id to start a fresh editor instance.
<EmployeeEditor key={employee.id} employee={employee} />
```

> **Interview point:** Defining a component inside another component creates a new function identity and can unexpectedly reset its state.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How can you avoid contradictory UI state?', md=r'''
Model mutually exclusive states explicitly instead of keeping unrelated booleans such as loading, saved and failed that can all become true. A status value like idle, loading, success or error describes the request lifecycle. Keep data and error fields consistent with that status, or use a reducer for larger workflows.

> **Interview point:** For a submission workflow, explain the allowed transitions and what the user sees in each one.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How does useState work and what is lazy initialization?', md=r'''
`useState` returns the state value and a stable setter. Its initial argument is used for initialization, not as a reset whenever props change. Pass a function to lazily compute expensive initial state: useState(() => `createInitialRows()`). Initializers and updater functions must be pure and may be called extra times in development Strict Mode.

> **Interview point:** To store a function as state, wrap it: setHandler(() => nextHandler).
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How does the useEffect dependency array work?', md=r'''
No array runs the effect after every commit. An empty array has no reactive dependencies, so it does not re synchronize for prop changes. [roomId] re synchronizes when roomId changes. Include reactive values read by the setup; React compares dependencies using Object.is. New object and function identities can trigger another run.

> **Interview point:** Do not suppress the dependency linter to force lifecycle behavior. Restructure the effect or move stable constants outside the component.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='Why is cleanup important in useEffect?', md=r'''
Cleanup reverses the synchronization started by setup. Remove listeners, clear timers, close connections or cancel requests. React invokes cleanup before the next setup when dependencies change, and when the component unmounts. In development Strict Mode, an additional setup and cleanup cycle checks whether this logic is safe.

```jsx
useEffect(() => {
  const id = setInterval(() => setCount(c => c + 1), 1000);
  return () => clearInterval(id);
}, []);
```

> **Interview point:** Cleanup must use the exact resource from its setup, not an unrelated current subscription.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is a stale closure in React, and how do you fix it?', md=r'''
A callback can capture values from an earlier render and keep using them later. An interval with an empty dependency array that calls setCount(count + 1) captures the initial count. Use a functional updater for previous state, declare appropriate effect dependencies, or use a suitable ref or Effect Event for latest values.

> **Interview point:** Do not add a ref just to hide a missing synchronization dependency. Determine which value should cause the effect to restart.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='Why can useEffect create an infinite loop?', md=r'''
A loop occurs when an effect updates state and that update changes a dependency that causes the same effect to run again. A newly created object in the dependency array is another common trigger. Often the best fix is to remove an effect that only calculates derived data.

> **Interview point:** Identify the state write and the changing dependency first. Adding [] without understanding the dependency can introduce stale data.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How does useRef differ from useState?', md=r'''
`useRef` holds a mutable current property whose ref object persists across renders. Changing current does not request a render. Use it for DOM access, timer IDs or an imperative value that is not displayed. `useState` is appropriate for data that determines UI output.

```jsx
import { useRef } from "react";

function FocusInput() {
  const input = useRef(null);
  return <><input ref={input} aria-label="Name" />
    <button onClick={() => input.current?.focus()}>Focus</button></>;
}
```

> **Interview point:** Read or write refs in handlers and effects as appropriate; avoid relying on ref mutation during rendering.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How does useLayoutEffect differ from useEffect?', md=r'''
`useLayoutEffect` runs after DOM updates but before the browser repaints, so it can measure and adjust layout without an intermediate visible frame. It blocks painting and should be reserved for cases such as tooltip positioning. `useEffect` is normally preferred for synchronization that does not require pre paint measurement.

> **Interview point:** Do not promise that `useEffect` always runs after paint; interaction related scheduling can differ.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is useId, and why should it not generate list keys?', md=r'''
`useId` provides an ID useful for relationships such as label htmlFor and input id, including server rendering and hydration. It is not a replacement for data identity. A list key should come from the corresponding item so that identity follows the item through reordering.

> **Interview point:** Use one ID to associate accessible controls; use database IDs for employee rows.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What do useTransition and useDeferredValue do?', md=r'''
`useTransition` marks selected state updates as non urgent and provides pending status. `useDeferredValue` lets part of the UI use a deferred version of a changing value. Both can preserve responsiveness during expensive rendering. They do not make CPU work free or automatically cancel API requests.

```jsx
import { memo, useDeferredValue, useState } from "react";

const Results = memo(function Results({ query, employees }) {
  const visible = employees.filter(employee =>
    employee.name.toLowerCase().includes(query.toLowerCase()));
  return <ul>{visible.map(employee =>
    <li key={employee.id}>{employee.name}</li>)}</ul>;
});

function Search({ employees }) {
  const [query, setQuery] = useState("");
  const deferred = useDeferredValue(query);
  return <><input aria-label="Search" value={query}
    onChange={event => setQuery(event.target.value)} />
    <Results query={deferred} employees={employees} /></>;
}
```

> **Interview point:** Update controlled text input state urgently. Defer the expensive results area, and debounce separately if you need fewer requests.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is useSyncExternalStore for?', md=r'''
`useSyncExternalStore` connects React to an external store using subscribe and getSnapshot, with getServerSnapshot when server rendering is involved. React can read a consistent snapshot and subscribe to changes. Store libraries may use it internally. The snapshot must be stable while underlying data is unchanged.

> **Interview point:** Returning a fresh object on every getSnapshot call can break the expected snapshot contract.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What changed about refs in React 19?', md=r'''
React 19 function components can receive ref as a prop. React 18 function components generally use forwardRef when forwarding a ref. `useImperativeHandle` exposes a restricted imperative handle, such as `focus()`, instead of every DOM detail. This is useful for reusable inputs with a carefully defined interface.

> **Interview point:** Label the version. Do not use the React 19 ref prop pattern in a React 18 codebase without adapting it.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is the use API in React, and how does it relate to Suspense?', md=r'''
use can read a context or a supported cached Promise during rendering. A pending Promise suspends the component, while a rejected one reaches an error boundary. Unlike ordinary Hooks, use may appear in conditions and loops, but it must still run inside a component or Hook and cannot be placed in try and catch.

> **Interview point:** Do not create a fresh Promise on each client render. Use a framework supported or otherwise stable cached Promise.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What does StrictMode do in React?', md=r'''
StrictMode enables development checks for issues such as impure rendering, incomplete effect cleanup and ref callback cleanup. Some functions run extra times in development. These checks do not mean production intentionally repeats every request. The exact checks can depend on where the StrictMode boundary sits.

> **Interview point:** Fix non idempotent setup and missing cleanup instead of turning off StrictMode to hide a bug.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is React Compiler, and does it replace all memoization?', md=r'''
React Compiler is an opt in build tool that can automatically memoize eligible components and calculations. It reduces the need for many manual memo, `useMemo` and `useCallback` optimizations when enabled. It still relies on valid React code and cannot fix bad ownership, incorrect dependencies, expensive network design or every integration boundary.

> **Interview point:** Check whether the project actually enables the compiler. Its presence should not be assumed just because React is installed.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do client rendering, server rendering and hydration differ?', md=r'''
Client rendering builds UI in the browser using JavaScript. Server rendering produces HTML before it reaches the browser, improving initial content delivery in suitable applications. Hydration attaches React behavior to existing server HTML. Initial server and client output must match; random values and browser only assumptions can create mismatches.

> **Interview point:** SSR is not a guarantee of good SEO or speed. Include cache strategy, data delivery and JavaScript cost in the tradeoff.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What are Actions, useActionState and useFormStatus in React 19?', md=r'''
In React 19, an Action can model an asynchronous update or form submission. `useActionState` associates an action result with state and pending status. A function passed to form action receives FormData. `useFormStatus` reads submission status for a parent form, so its consumer must be inside that form.

> **Interview point:** Expected validation errors can be returned as state. Manual dispatch needs the appropriate Action or transition context.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='When should you use useEffectEvent?', md=r'''
`useEffectEvent`, introduced in React 19.2, extracts event like logic used by effects that must read latest committed props or state without causing re synchronization. For example, a connection effect depends on roomId while a notification reads the latest theme. Call an Effect Event only from effects or other permitted Effect Event logic.

> **Interview point:** It is not a shortcut for hiding required dependencies, and it is not a callback to pass to child components.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is client-side routing, and what does React Router provide?', md=r'''
Client side routing changes the displayed view according to the URL without a full browser document navigation for each link. React Router offers declarative, data and framework modes with different capabilities. In declarative mode, BrowserRouter, Routes, Route and Link define navigation and matching.

```jsx
// React Router declarative mode; pages supplied by the application.
import { BrowserRouter, Routes, Route, Link, Outlet } from "react-router";

function Layout() {
  return <><nav><Link to="/employees">Employees</Link></nav><Outlet /></>;
}

function Employees() { return <h1>Employees</h1>; }
function Employee() { return <h1>Employee detail</h1>; }
function NotFound() { return <h1>Page not found</h1>; }
export function AppRoutes() {
  return <BrowserRouter><Routes>
    <Route element={<Layout />}>
      <Route path="employees" element={<Employees />} />
      <Route path="employees/:id" element={<Employee />} />
      <Route path="*" element={<NotFound />} />
    </Route>
  </Routes></BrowserRouter>;
}
```

> **Interview point:** Configure the web server to support deep links. Use a normal anchor for external destinations or intentional full document navigation. This uses current react-router imports; older projects commonly import these APIs from react-router-dom.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do nested routes, route parameters and query strings work in React Router?', md=r'''
Nested routes let a parent layout remain while an Outlet displays the matched child. Route parameters identify resources, such as /employees/:id. Query parameters represent shareable view state such as search, page and sort order. Read them through router APIs and validate their values before using them.

> **Interview point:** Do not store all filters only in local state if users need bookmarkable views or browser back navigation.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How would you implement protected routes in React?', md=r'''
A route wrapper can wait for session resolution, show a loading state, and redirect anonymous users to sign in. It can hide views that the user is not meant to access. The backend must still enforce authentication and authorization for every protected API; JavaScript route checks can be bypassed.

> **Interview point:** Distinguish an unknown session from a confirmed anonymous session to avoid redirect flicker.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='Why is Redux Toolkit preferred over handwritten Redux boilerplate?', md=r'''
Redux Toolkit provides configureStore and createSlice to simplify store setup, action creation and reducer logic. Slice reducers can use mutation style syntax because Immer produces an immutable result. That does not permit mutating arbitrary React state or existing objects outside an Immer draft.

```jsx
// store.js
import { configureStore, createSlice } from "@reduxjs/toolkit";

const counterSlice = createSlice({
  name: "counter",
  initialState: { value: 0 },
  reducers: {
    increment(state) { state.value += 1; }
  }
});

export const { increment } = counterSlice.actions;
export const store = configureStore({
  reducer: { counter: counterSlice.reducer }
});

// In a component file, import store and increment from store.js.
import { Provider, useDispatch, useSelector } from "react-redux";

function CountButton() {
  const value = useSelector(state => state.counter.value);
  const dispatch = useDispatch();
  return <button onClick={() => dispatch(increment())}>{value}</button>;
}

export function App() {
  return <Provider store={store}><CountButton /></Provider>;
}
```

> **Interview point:** Explain where the draft is valid. Keep network requests out of reducers and use suitable async tools.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do you fetch data safely in React?', md=r'''
Represent loading, success, empty and error states. Check `response.ok` because fetch does not reject for every HTTP error. Cancel obsolete requests and prevent an old response from committing after a newer request. For complex applications, route loaders or a server state library can handle caching and coordination better than ad hoc effects.

> **Interview point:** An `AbortController` is useful, but a guarded completion also makes ownership explicit. See the two fetch exercises (employee details and useFetch).
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How should you integrate React with Spring Boot APIs?', md=r'''
Agree on request and response contracts, pagination, validation errors and authorization behavior. Centralize API configuration and request handling, while components focus on presentation. A same origin deployment or reverse proxy simplifies browser access. A cross origin deployment requires correct backend CORS configuration, especially with cookies or Authorization headers.

> **Interview point:** Do not use mode: no-cors as a CORS fix. It generally creates an opaque response that application JavaScript cannot read.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do you handle API failures, retries and cancellation in React?', md=r'''
Separate validation failures, authentication expiry, authorization denial, network failure and server failure. Retry only suitable transient operations using limits and backoff. Blindly repeating a create or payment request can duplicate work; use a server supported idempotency contract when needed. Cancel obsolete reads and show a recoverable message.

> **Interview point:** For a 401, a controlled refresh may help; 403 usually requires a permission explanation rather than a refresh loop.

| Failure | Typical response |
|---|---|
| 400 or 422 | Show validation errors according to API contract |
| 401 | Resolve session expiry or return to sign in |
| 403 | Explain missing permission |
| 409 or 412 | Handle conflict or stale version |
| 429 | Respect rate limits and retry policy |
| 5xx or network failure | Recover safely with bounded retries where appropriate |
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do React Testing Library queries differ?', md=r'''
getBy expects an element to exist now and throws if it is missing. queryBy returns null for absence and is useful for disappearance assertions. findBy waits for an element to appear and returns a Promise. Prefer semantic queries such as getByRole with an accessible name, or getByLabelText for inputs.

> **Interview point:** Use findBy for async arrival. Avoid arbitrary sleeps and selectors tied to styling.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do you test asynchronous interactions in React?', md=r'''
Create a userEvent instance and await typing and clicks. Await the observable result with findBy or a focused waitFor assertion. Control the request response using a test stub or request interception. Test both success and failure. Make the test end only after the behavior it claims to verify has happened.

> **Interview point:** If testing debounced behavior with fake timers, configure timer advancement for userEvent and clean up timers after the test.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do you test a React component that uses a router or store?', md=r'''
Render it with the actual providers it requires, using a memory based router and a fresh store for each test. Initialize a meaningful URL and state, then drive the user interaction and assert the outcome. A small reusable render helper can reduce setup while allowing each test to override inputs.

> **Interview point:** Do not reuse a mutable global store across tests; leaked state creates order dependent failures.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How does TypeScript help React development?', md=r'''
TypeScript checks component props, callback payloads, state shapes and return types at compile time. It catches incompatible uses before execution and improves refactoring. Discriminated unions are useful for loading and result states. API JSON still needs runtime validation or trustworthy schema handling because TypeScript types are erased.

> **Interview point:** Prefer specific types to any. TypeScript does not prove that a network response has the declared shape.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do you type events and component props in React with TypeScript?', md=r'''
Define a props type for values and callbacks, and use the appropriate React event type when you need an event object. A business callback such as onSave(employee) is often clearer than exposing the entire browser event. In .tsx files, use import type for types when the toolchain expects it.

```tsx
import type { ChangeEvent } from "react";

type NameInputProps = {
  value: string;
  onChange: (value: string) => void;
};

function NameInput({ value, onChange }: NameInputProps) {
  const change = (event: ChangeEvent<HTMLInputElement>) =>
    onChange(event.currentTarget.value);
  return <input aria-label="Name" value={value} onChange={change} />;
}
```

> **Interview point:** For a text input, ChangeEvent<HTMLInputElement> exposes currentTarget.value with the correct element type.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What are common accessibility requirements in React?', md=r'''
Use semantic HTML, labels connected to controls, descriptive button names, meaningful image alternatives and visible focus. Support keyboard navigation and announce important dynamic feedback appropriately. A clickable div needs extra behavior and semantics, so a native button is usually better. Focus should move and return predictably when a dialog opens and closes.

> **Interview point:** ARIA does not automatically add keyboard behavior. Prefer a native control when it satisfies the requirement.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What are error boundaries, and what do they not catch?', md=r'''
Error boundaries render fallback UI when descendant rendering or lifecycle work throws. A class can implement getDerivedStateFromError and componentDidCatch; libraries provide reusable boundaries. They do not catch ordinary event handler errors, arbitrary timer failures or all server rendering errors. Handle expected request failures in the appropriate async workflow.

> **Interview point:** Place boundaries around useful recovery regions so one failed widget does not necessarily replace the entire screen.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: build a counter and explain repeated updates', md=r'''
This complete component increments from the pending state, adds three reliably, and resets to zero. The updater form avoids depending on a captured count for relative changes. The reset sets an absolute value. Each mounted Counter instance owns its own state.

```jsx
import { useState } from "react";

export function Counter() {
  const [count, setCount] = useState(0);
  function addThree() {
    setCount(c => c + 1);
    setCount(c => c + 1);
    setCount(c => c + 1);
  }
  return <section>
    <h2>Counter</h2>
    <output aria-label="Count">{count}</output>
    <button onClick={() => setCount(c => c + 1)}>Add</button>
    <button onClick={addThree}>Add three</button>
    <button onClick={() => setCount(0)}>Reset</button>
  </section>;
}
```

### Checks
Initial value is 0; Add gives 1; Add three gives 4; Reset returns 0. Explain the result of replacing the three updaters with setCount(count + 1).
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: build a todo list with add, toggle and delete', md=r'''
The list stores independent objects with stable IDs. Adding trims the input and rejects an empty value. Toggle maps to a copied object, while removal filters by ID. Generate IDs when creating data, not during rendering. This example is local to the browser and does not persist between page reloads.

```jsx
import { useState } from "react";

export function TodoList() {
  const [text, setText] = useState("");
  const [todos, setTodos] = useState([]);
  function add(event) {
    event.preventDefault();
    const title = text.trim();
    if (!title) return;
    const todo = { id: crypto.randomUUID(), title, done: false };
    setTodos(list => [...list, todo]);
    setText("");
  }
  function toggle(id) {
    setTodos(list => list.map(todo => todo.id === id
      ? { ...todo, done: !todo.done } : todo));
  }
  return <section>
    <form onSubmit={add}>
      <label>Task <input value={text}
        onChange={e => setText(e.target.value)} /></label>
      <button type="submit">Add task</button>
    </form>
    <ul>{todos.map(todo => <li key={todo.id}>
      <label><input type="checkbox" checked={todo.done}
        onChange={() => toggle(todo.id)} />{todo.title}</label>
      <button onClick={() => setTodos(list =>
        list.filter(item => item.id !== todo.id))}>
        Delete {todo.title}
      </button>
    </li>)}</ul>
  </section>;
}
```

### Checks
Whitespace only input adds nothing; toggling one task leaves others unchanged; deleting the first task preserves the other task identities.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: build a debounced search input', md=r'''
The custom Hook waits until typing has been quiet for delay milliseconds before committing the value. Its cleanup cancels the previous timer. The input itself remains controlled by immediate state, so typing stays responsive. The example filters local employee data; use the debounced query as a request parameter for remote search.

```jsx
import { useEffect, useState } from "react";

function useDebouncedValue(value, delay = 300) {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const id = setTimeout(() => setDebounced(value), delay);
    return () => clearTimeout(id);
  }, [value, delay]);
  return debounced;
}

export function EmployeeSearch({ employees }) {
  const [query, setQuery] = useState("");
  const debounced = useDebouncedValue(query);
  const visible = employees.filter(employee =>
    employee.name.toLowerCase().includes(debounced.toLowerCase()));
  return <section>
    <label>Search employees <input value={query}
      onChange={e => setQuery(e.target.value)} /></label>
    {query !== debounced && <p>Updating search...</p>}
    <ul>{visible.map(employee =>
      <li key={employee.id}>{employee.name}</li>)}</ul>
    {visible.length === 0 && <p>No employees found</p>}
  </section>;
}
```

### Checks
Rapid typing commits only the final query after 300 ms; clearing works; unmount cancels the timer. Debouncing reduces invocation frequency, while `useDeferredValue` schedules rendering.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: fetch employee details without displaying an obsolete response', md=r'''
Each effect owns its request and an active flag. Cleanup aborts the request and blocks obsolete completion. The result records the ID it belongs to, so changing the selected employee displays a loading state immediately rather than showing a previous employee under the new selection. Non successful HTTP responses become errors.

```jsx
import { useEffect, useState } from "react";

export function EmployeeDetails({ id }) {
  const [result, setResult] = useState({ id: null, status: "idle" });
  useEffect(() => {
    let active = true;
    const controller = new AbortController();
    async function load() {
      try {
        const url = `/api/employees/${encodeURIComponent(id)}`;
        const response = await fetch(url, {
          signal: controller.signal
        });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        if (active) setResult({ id, status: "success", data });
      } catch (error) {
        if (active && error.name !== "AbortError") {
          setResult({ id, status: "error", error: error.message });
        }
      }
    }
    load();
    return () => { active = false; controller.abort(); };
  }, [id]);
  const view = result.id === id && result.status !== "idle"
    ? result : { status: "loading" };
  if (view.status === "loading") return <p>Loading employee...</p>;
  if (view.status === "error") return <p role="alert">{view.error}</p>;
  return <h2>{view.data.name}</h2>;
}
```

### Checks
Switch from A to B before A responds; only B may appear. Test 404, network failure, empty data contract and unmount. Aborting does not guarantee the server stops its own work.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: write a reusable useFetch Hook with loading and error states', md=r'''
This Hook supports a stable URL, cancellation, a request specific result and explicit retry through a revision number. A changed URL immediately returns a loading view without exposing data from the old URL. It is an educational read only Hook: it does not implement caching, deduplication, authentication refresh or mutation coordination.

```jsx
import { useEffect, useState } from "react";

export function useFetch(url) {
  const [revision, setRevision] = useState(0);
  const [result, setResult] = useState(null);
  useEffect(() => {
    let active = true;
    const controller = new AbortController();
    async function load() {
      try {
        const response = await fetch(url, { signal: controller.signal });
        if (!response.ok) throw new Error(`HTTP ${response.status}`);
        const data = await response.json();
        if (active) setResult({ url, revision, data, error: null });
      } catch (error) {
        if (active && error.name !== "AbortError") {
          setResult({ url, revision, data: null, error });
        }
      }
    }
    load();
    return () => { active = false; controller.abort(); };
  }, [url, revision]);
  const current = result?.url === url && result.revision === revision;
  return {
    data: current ? result.data : null,
    error: current ? result.error : null,
    loading: !current,
    retry: () => setRevision(value => value + 1)
  };
}

// Inside a component:
// const { data, loading, error, retry } = useFetch("/api/employees");
```

### Checks
URL change, retry, HTTP failure and unmount. Keep URL inputs stable; for production server state, evaluate a query cache or route data layer.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: implement client-side pagination', md=r'''
Calculate a safe page and slice only the visible rows. The component handles empty data and clamps a page when the dataset shrinks. The page size is a fixed positive number in this example. This approach only controls display: all items have already been transferred, so it is inappropriate as the sole solution for a very large API response.

```jsx
import { useState } from "react";

export function PagedEmployees({ employees }) {
  const [page, setPage] = useState(1);
  const size = 5;
  const pages = Math.max(1, Math.ceil(employees.length / size));
  const current = Math.min(page, pages);
  const visible = employees.slice((current - 1) * size, current * size);
  return <section>
    <ul>{visible.map(employee =>
      <li key={employee.id}>{employee.name}</li>)}</ul>
    {!employees.length && <p>No employees</p>}
    <button disabled={current === 1}
      onClick={() => setPage(current - 1)}>Previous</button>
    <span> Page {current} of {pages} </span>
    <button disabled={current === pages}
      onClick={() => setPage(current + 1)}>Next</button>
  </section>;
}
```

### Checks
Zero rows, an exact page boundary, a partial last page and deleting items on the last page. For server paging, include page and filters in the query key.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: build a validated sign-in form with submission states', md=r'''
The component receives an async signIn(email, password) function from its API layer. It validates a minimum example contract, prevents repeated submission while pending, preserves the draft on failure and shows success separately. The example regex is a simple UI check; the authentication service decides whether credentials are valid.

```jsx
import { useState } from "react";

export function SignIn({ signIn }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [status, setStatus] = useState("idle");
  const [error, setError] = useState("");
  async function submit(event) {
    event.preventDefault();
    if (status === "pending") return;
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) || !password) {
      setError("Enter a valid email and password.");
      return;
    }
    setStatus("pending");
    setError("");
    try {
      await signIn(email.trim(), password);
      setPassword("");
      setStatus("success");
    } catch {
      setError("Sign in failed. Check your details and try again.");
      setStatus("error");
    }
  }
  if (status === "success") return <p role="status">Signed in</p>;
  return <form onSubmit={submit} noValidate>
    <label>Email <input type="email" autoComplete="username"
      value={email} onChange={e => setEmail(e.target.value)} /></label>
    <label>Password <input type="password" autoComplete="current-password"
      value={password} onChange={e => setPassword(e.target.value)} /></label>
    {error && <p role="alert">{error}</p>}
    <button disabled={status === "pending"} type="submit">
      {status === "pending" ? "Signing in..." : "Sign in"}
    </button>
  </form>;
}
```

### Checks
Invalid email, empty password, rejected credentials, pending button and success. Never log the password or expose it in a URL.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: implement a cart reducer with immutable updates', md=r'''
The reducer handles adding, changing quantity and removing an item. Existing product IDs are combined instead of duplicating rows. Prices use integer cents to avoid ordinary binary floating point totals; actual financial systems need an agreed currency and rounding contract. The returned total is derived from the cart rather than stored separately.

```jsx
import { useReducer } from "react";

function cartReducer(state, action) {
  switch (action.type) {
    case "add": {
      const exists = state.some(item => item.id === action.item.id);
      return exists ? state.map(item => item.id === action.item.id
        ? { ...item, quantity: item.quantity + 1 } : item)
        : [...state, { ...action.item, quantity: 1 }];
    }
    case "quantity":
      if (!Number.isInteger(action.quantity) || action.quantity < 0) {
        return state;
      }
      return action.quantity === 0
        ? state.filter(item => item.id !== action.id)
        : state.map(item => item.id === action.id
          ? { ...item, quantity: action.quantity } : item);
    case "remove":
      return state.filter(item => item.id !== action.id);
    default: return state;
  }
}

export function useCart() {
  const [items, dispatch] = useReducer(cartReducer, []);
  const totalCents = items.reduce((sum, item) =>
    sum + item.priceCents * item.quantity, 0);
  return { items, totalCents, dispatch };
}
```

### Checks
Repeated add increases quantity; zero quantity removes; total changes correctly; invalid quantity is ignored. dispatch({type: "add", item: product}) is the input contract.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: build a theme provider and a guarded custom Hook', md=r'''
The provider owns the current theme and delivers it with a toggle function. The custom Hook throws a useful error if used outside the provider instead of silently accepting an invalid default. The example uses Context.Provider for compatibility with React 18 and 19. Its memoized value avoids unnecessary object identity changes.

```jsx
import { createContext, useContext, useMemo, useState } from "react";

const ThemeContext = createContext(null);
export function ThemeProvider({ children }) {
  const [theme, setTheme] = useState("light");
  const value = useMemo(() => ({
    theme,
    toggle: () => setTheme(t => t === "light" ? "dark" : "light")
  }), [theme]);
  return <ThemeContext.Provider value={value}>
    {children}
  </ThemeContext.Provider>;
}

export function useTheme() {
  const value = useContext(ThemeContext);
  if (value === null) throw new Error("ThemeProvider is required");
  return value;
}

export function ThemeButton() {
  const { theme, toggle } = useTheme();
  return <button onClick={toggle}>Theme: {theme}</button>;
}

// Usage: <ThemeProvider><ThemeButton /></ThemeProvider>
```

### Checks
The consumer reads light initially, toggles to dark, and fails clearly without a provider. Theme consumers still update when the theme changes.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: build an accessible reusable selection control', md=r'''
Use a native select when the requirement is a single selection from a list. The browser supplies keyboard navigation, selection behavior and native accessibility support. The component passes the selected ID to the owner rather than copying it into independent state. A searchable custom combobox has a substantially larger keyboard and ARIA contract.

```jsx
import { useId } from "react";

export function EmployeeSelect({ employees, value, onChange }) {
  const id = useId();
  return <div>
    <label htmlFor={id}>Employee</label>
    <select id={id} value={value}
      onChange={event => onChange(event.target.value)}>
      <option value="">Choose an employee</option>
      {employees.map(employee => <option key={employee.id}
        value={String(employee.id)}>{employee.name}</option>)}
    </select>
  </div>;
}
```

### Checks
Select by keyboard, maintain label association, render the empty option and update the parent value. Do not recreate a select with clickable divs for visual styling alone.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: build a modal using a portal and native dialog', md=r'''
The portal places the dialog in `document.body` while preserving its React ownership. A mount effect acquires the browser host, making the initial render safe without document access. A layout effect synchronizes the native modal state before paint. Native showModal supplies modal behavior; the caller controls open and closes through onClose.

```jsx
import { useEffect, useId, useLayoutEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";

export function Modal({ open, onClose, title, children }) {
  const [host, setHost] = useState(null);
  const dialog = useRef(null);
  const titleId = useId();
  useEffect(() => setHost(document.body), []);
  useLayoutEffect(() => {
    if (!host) return;
    const node = dialog.current;
    if (open && !node.open) node.showModal();
    if (!open && node.open) node.close();
    return () => { if (node.open) node.close(); };
  }, [host, open]);
  if (!host) return null;
  return createPortal(
    <dialog ref={dialog} aria-labelledby={titleId}
      onCancel={event => { event.preventDefault(); onClose(); }}>
      <h2 id={titleId}>{title}</h2>
      {children}
      <button type="button" onClick={onClose}>Close</button>
    </dialog>, host);
}

// The parent must set open=false in its onClose callback.
```

### Checks
Escape invokes onClose, the close button works, focus returns appropriately, and the title labels the dialog. Add product specific initial focus and test focus restoration in real browsers.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: write an error boundary with a fallback and reset', md=r'''
The boundary stores whether descendant rendering failed and supplies a fallback with a retry button. Resetting the boundary attempts to render its children again; if the underlying problem still exists, it fails again. Log diagnostic information to an approved service without secrets. The key can reset the boundary when navigating to another resource.

```jsx
import { Component } from "react";

export class ErrorBoundary extends Component {
  state = { failed: false };
  static getDerivedStateFromError() {
    return { failed: true };
  }
  componentDidCatch(error, info) {
    // Replace with the application's approved logging service.
    console.error("Render failure", error, info.componentStack);
  }
  render() {
    if (this.state.failed) return <section role="alert">
      <p>This section could not be displayed.</p>
      <button onClick={() => this.setState({ failed: false })}>
        Try again
      </button>
    </section>;
    return this.props.children;
  }
}

// Usage: <ErrorBoundary key={employeeId}><Profile /></ErrorBoundary>
```

### Checks
Descendant render throws, fallback appears and retry resets the error flag. Do not expect this boundary to handle an ordinary rejected fetch in an effect automatically.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: model request states safely with a TypeScript union', md=r'''
A discriminated union connects each status to its valid fields. Success must contain employees, error must contain a message, and loading does not pretend to contain usable data. TypeScript narrows the union through the switch statement. The never assignment makes adding a new status without rendering it a compile time error.

```tsx
type Employee = { id: number; name: string };
type RequestState =
  | { status: "loading" }
  | { status: "error"; message: string }
  | { status: "success"; data: Employee[] };
export function EmployeeResults({ state }: { state: RequestState }) {
  switch (state.status) {
    case "loading": return <p>Loading...</p>;
    case "error": return <p role="alert">{state.message}</p>;
    case "success": return state.data.length === 0
      ? <p>No employees</p>
      : <ul>{state.data.map(employee =>
          <li key={employee.id}>{employee.name}</li>)}</ul>;
    default: {
      const unreachable: never = state;
      return unreachable;
    }
  }
}
```

### Checks
Passing success without data fails type checking; adding another status requires handling it. Runtime API input still needs validation.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: write a behavior test for the counter', md=r'''
This Jest test imports the Counter from the counter exercise, clicks through its public UI and checks the output. It needs React Testing Library, userEvent, jest-dom and a DOM capable test environment. The test observes user behavior instead of inspecting state variables or spying on `useState`.

```jsx
import "@testing-library/jest-dom";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Counter } from "./Counter";

test("increments by three and resets", async () => {
  const user = userEvent.setup();
  render(<Counter />);
  const output = screen.getByLabelText("Count");
  expect(output).toHaveTextContent("0");
  await user.click(screen.getByRole("button", { name: "Add three" }));
  expect(output).toHaveTextContent("3");
  await user.click(screen.getByRole("button", { name: "Reset" }));
  expect(output).toHaveTextContent("0");
});
```

### Checks
The test fails if Add three only adds one, or Reset stops working. In Vitest, use its matching jest-dom integration and test imports.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='React coding: build a React 19 form using useActionState', md=r'''
The action receives previous state and FormData, performs validation and calls a JSON API. Expected failures return an error message. The returned formAction is passed to the form, so React manages the Action context and exposes pending state. The fields are uncontrolled; successful form Actions may reset them.

```jsx
import { useActionState } from "react";

async function saveEmployee(previousState, formData) {
  const name = String(formData.get("name") ?? "").trim();
  if (!name) return { error: "Name is required", message: "" };
  try {
    const response = await fetch("/api/employees", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name })
    });
    if (!response.ok) {
      return { error: "Employee could not be saved", message: "" };
    }
    return { error: "", message: "Employee saved" };
  } catch {
    return { error: "Network failure. Try again.", message: "" };
  }
}

export function EmployeeForm() {
  const [state, formAction, pending] = useActionState(
    saveEmployee, { error: "", message: "" });
  return <form action={formAction}>
    <label>Name <input name="name" required /></label>
    <button type="submit" disabled={pending}>
      {pending ? "Saving..." : "Save"}
    </button>
    {state.error && <p role="alert">{state.error}</p>}
    {state.message && <p role="status">{state.message}</p>}
  </form>;
}
```

### Checks
Missing name, API rejection, disabled pending button and success feedback. On a React 18 project, use a normal submit handler instead. If drafts must survive returned validation errors, control or restore the field values.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='Several requests fail with 401 at once. How would you recover?', md=r'''
Use one shared refresh operation rather than one refresh per failed request. Pending callers await the same outcome, then retry the original request at most once when the session is valid. Mark retried requests so a repeated 401 cannot create a loop. If refresh fails, clear session owned caches and return to sign in. Protect the refresh endpoint through the backend authentication design.

> **Interview point:** Explain concurrency, retry limits, safe replay of request bodies and logout cleanup. Do not retry every 403, or store session state independently in every component.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='An input loses focus or a child keeps re-rendering. How do you debug it?', md=r'''
First distinguish a render from a remount. Check random or changing keys, component types defined inside render, and conditional tree positions when focus or local state resets. For excessive rendering, inspect state placement, context changes and unstable object or function props. Profile before adding memo. Reproduce the smallest failing interaction and verify the fix preserves behavior.

> **Interview point:** Focus loss often indicates identity replacement. Extra renders alone do not necessarily mean a new DOM node was created.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How would you organize a maintainable React codebase?', md=r'''
Organize by business feature, with shared UI components, an API client, routing, session management and test utilities as separate concerns. Keep business calculations testable outside rendering. Define ownership of server data, URL state and drafts. Use typed contracts, consistent lint rules and small reviewed changes. Prefer explicit feature boundaries to moving every file into one giant components directory.

> **Interview point:** Describe a change path: adding employee editing touches its feature, API contract and tests without changing unrelated dashboard code.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='Design an employee portal in React backed by Spring Boot', md=r'''
Clarify roles, searchable lists, employee detail editing and expected data volume. Use a router for list and detail URLs; put filters and paging in query parameters. A data layer owns cached API responses, while the editor owns an unsaved draft. Spring Boot enforces access and validates writes. Add request cancellation, save conflict handling, accessible forms, section error boundaries and lazy loading for reports. Monitor slow interactions and request failures.

> **Interview point:** For concurrent edits, explain a backend version or ETag contract with 409 or 412 handling, then compare SPA delivery with SSR based on actual content and latency needs.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='What are HTTP methods? Explain GET, POST, PUT, PATCH and DELETE.', md=r'''
HTTP methods communicate the intended action for a resource. GET retrieves data. POST submits data for processing or creates a subordinate resource. PUT creates or replaces the state of a resource at a known URI. PATCH applies a partial modification. DELETE requests removal of a resource.

```text
GET    /api/employees/101
POST   /api/employees
PUT    /api/employees/101
PATCH  /api/employees/101
DELETE /api/employees/101
```

> **Interview point:** Choose a method based on the operation's meaning, not based only on whether the request has a body or response body.

| Method | Typical purpose | Safe? | Idempotent? |
|---|---|---|---|
| GET | Retrieve a representation | Yes | Yes |
| POST | Submit data / trigger processing / create subordinate resource | No | Not guaranteed |
| PUT | Create or replace a resource at a known URI | No | Yes |
| PATCH | Partially modify a resource | No | Not guaranteed |
| DELETE | Remove a resource | No | Yes (by semantics) |
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='Can we perform database UPDATE operations inside a GET API? Why should we avoid it?', md=r'''
Technically, Java code inside a GET handler can update the database. However, it violates GET's safe semantics. Browsers, crawlers, prefetchers, caches, proxies, or monitoring tools may issue GET requests automatically or repeat them. A state-changing GET can therefore cause unintended updates. Use POST, PUT, or PATCH according to the business operation.

```java
// Avoid this: GET should not change business state.
@GetMapping("/employees/process")
public ResponseEntity<Void> processEmployees() {
    employeeService.fetchAndUpdateEmployees();
    return ResponseEntity.noContent().build();
}

// Better: POST triggers the processing operation.
@PostMapping("/employees/process")
public ResponseEntity<Void> processEmployeesPost() {
    employeeService.fetchAndUpdateEmployees();
    return ResponseEntity.noContent().build();
}
```

> **Interview point:** HTTP method semantics matter even if the same Java code could technically run under any mapping.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='Can we use POST without passing request parameters or a request body?', md=r'''
Yes. A POST request can have no query parameters and no body. It can represent a command to start a server-side operation using information already available to the server, such as queued work or eligible database records.

```java
@PostMapping("/jobs/reconcile")
public ResponseEntity<Void> reconcile() {
    reconciliationService.reconcilePendingRecords();
    return ResponseEntity.noContent().build();
}
```

> **Interview point:** Do not add meaningless parameters just to justify POST. Document what the endpoint does and protect it with authorization.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='Can a POST API return an empty response? Which HTTP status code should we use?', md=r'''
Yes. If the operation completed successfully and there is no response representation to return, use 204 No Content. If you want to return a success message or result object, use 200 OK. If a resource was created, 201 Created is often appropriate. If work was accepted but has not completed, use 202 Accepted.

```java
@PostMapping("/employees/recalculate")
public ResponseEntity<Void> recalculate() {
    employeeService.recalculateBalances();
    return ResponseEntity.noContent().build(); // HTTP 204
}
```

> **Interview point:** 204 responses must not contain a response body.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='What is the difference between PUT and POST when updating a resource?', md=r'''
PUT is suitable when the client knows the target resource URI and wants to create or replace that resource at that URI. POST is suitable when the server controls resource creation or when the request represents a command or processing operation. POST can update data as part of a business workflow, but PUT is often clearer for replacing a known resource.

```java
// Client identifies the resource being replaced.
@PutMapping("/employees/{id}")
public EmployeeDto update(@PathVariable long id,
                          @RequestBody EmployeeUpdateRequest request) {
    return employeeService.update(id, request);
}

// Server processes a command.
@PostMapping("/employees/{id}/activate")
public ResponseEntity<Void> activate(@PathVariable long id) {
    employeeService.activate(id);
    return ResponseEntity.noContent().build();
}
```

> **Interview point:** Do not choose PUT only because the word 'update' appears. Consider resource semantics and idempotency.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='Can we use GET to delete a database record? What problems can occur?', md=r'''
Technically it can be coded, but it is incorrect REST/HTTP design. GET is safe, so clients and intermediaries may invoke it without intending a state change. A link preview, crawler, prefetcher, or cache-related behavior could trigger deletion. Use DELETE for deleting a resource.

```java
// Correct approach
@DeleteMapping("/employees/{id}")
public ResponseEntity<Void> delete(@PathVariable long id) {
    employeeService.delete(id);
    return ResponseEntity.noContent().build();
}
```

> **Interview point:** Never place destructive actions behind links that can be fetched as GET requests.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='Which HTTP methods are idempotent and which are non-idempotent?', md=r'''
GET, HEAD, OPTIONS, PUT, and DELETE are defined as idempotent by HTTP semantics. POST is not guaranteed to be idempotent. PATCH is not guaranteed to be idempotent, although an API can define an idempotent PATCH operation.

> **Interview point:** Safe methods (such as GET) are also idempotent. PUT and DELETE are idempotent but not safe.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='What is the difference between Safe and Idempotent HTTP methods?', md=r'''
Safe means the client is requesting a read-only operation and does not intend to change server state. Idempotent means repeating the same request has the same intended effect as making it once. GET is both safe and idempotent. PUT and DELETE are idempotent but not safe.

```text
GET    /api/employees/101   // read-only: safe + idempotent
PUT    /api/employees/101   // changes state: not safe, idempotent
DELETE /api/employees/101   // changes state: not safe, idempotent
```

> **Interview point:** Logging or metrics may still be recorded during GET; the key is that GET should not cause a requested business-state change.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='Is POST idempotent? Can we make a POST API idempotent?', md=r'''
POST is not inherently idempotent. However, an application can make a POST operation effectively idempotent by accepting an idempotency key and storing the outcome associated with that key. Repeated requests with the same key return or reuse the original result rather than performing the business operation again.

```java
@PostMapping("/payments")
public ResponseEntity<PaymentResult> createPayment(
        @RequestHeader("Idempotency-Key") String key,
        @RequestBody PaymentRequest request) {
    PaymentResult result = paymentService.processOnce(key, request);
    return ResponseEntity.ok(result);
}

// Service idea:
// 1. Look up the key in a table with a UNIQUE constraint.
// 2. If completed, return the stored result.
// 3. If new, process and persist the result atomically.
// 4. Reject reuse of the same key with a different payload.
```

> **Interview point:** Use a database unique constraint and transaction-safe design; an in-memory map is not sufficient in a multi-instance system.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='How do you prevent duplicate database records when an API is called multiple times?', md=r'''
Use more than one layer where appropriate: database unique constraints, idempotency keys, transactions, and application-level validation. The database constraint is essential because two concurrent requests can pass an application check at the same time.

```sql
-- Example database protection
CREATE TABLE orders (
    id BIGINT PRIMARY KEY,
    request_key VARCHAR(100) NOT NULL UNIQUE,
    customer_id BIGINT NOT NULL
);
-- Before inserting, check the request key.
-- Still rely on the UNIQUE constraint to handle races.
-- Catch the duplicate-key exception and return the
-- previously stored result when appropriate.
```

> **Interview point:** Do not rely only on 'SELECT first, then INSERT'; concurrent requests can both observe that no row exists.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='An API fetches records, processes them and updates multiple records without accepting parameters. Which method would you choose and why?', md=r'''
I would generally choose POST because the endpoint triggers a server-side processing command that changes database state. It does not need request parameters or a request body to be POST. If processing completes synchronously and there is no response representation, return 204 No Content. If it only queues background work, return 202 Accepted.

```java
@PostMapping("/employees/process-pending")
public ResponseEntity<Void> processPendingEmployees() {
    employeeService.processPendingEmployees();
    return ResponseEntity.noContent().build();
}
```

> **Interview point:** Consider authorization, audit logging, transaction boundaries, concurrency control, and safe retry behavior.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='You need to trigger a background job that takes 5 minutes to complete. Which HTTP method and status code would you use?', md=r'''
Use POST to submit the command and start or enqueue the job. Return 202 Accepted because the request has been accepted but processing is not complete. Ideally return a job identifier and a URL where the client can check status.

```java
public record JobAcceptedResponse(String jobId, String statusUrl) {}
@PostMapping("/jobs/reconciliation")
public ResponseEntity<JobAcceptedResponse> startJob() {
    String jobId = jobService.enqueueReconciliation();
    JobAcceptedResponse body =
        new JobAcceptedResponse(jobId, "/api/jobs/" + jobId);
    return ResponseEntity.accepted().body(body); // HTTP 202
}

@GetMapping("/jobs/{jobId}")
public JobStatus getJobStatus(@PathVariable String jobId) {
    return jobService.getStatus(jobId);
}
```

> **Interview point:** 202 does not mean the job succeeded; it means the request was accepted for processing.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='An API retrieves employee details but internally updates the last-access timestamp. Is GET appropriate?', md=r'''
It depends on what the timestamp represents. If it is merely technical access logging or telemetry and not a meaningful business-state change, GET can still be appropriate. If the request changes business state, such as marking an employee record as viewed or changing a workflow status, that side effect should not be hidden in GET. Separate the tracking operation or use an appropriate state-changing method.

```java
@GetMapping("/employees/{id}")
public EmployeeDto getEmployee(@PathVariable long id) {
    // Read the employee. Technical access logging may be
    // recorded separately by a filter/interceptor.
    return employeeService.findById(id);
}

// If 'mark as reviewed' is a business action:
@PostMapping("/employees/{id}/mark-reviewed")
public ResponseEntity<Void> markReviewed(@PathVariable long id) {
    employeeService.markReviewed(id);
    return ResponseEntity.noContent().build();
}
```

> **Interview point:** Safe does not prohibit incidental effects such as logging, but GET must not request a business-state change.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q="How would you design an API to update only an employee's salary?", md=r'''
Use PATCH when the client is changing only part of the employee resource. Validate the salary, check authorization, and return the updated representation or 204 No Content. A dedicated salary sub-resource or action endpoint can also be appropriate depending on the domain.

```java
public record UpdateSalaryRequest(BigDecimal salary) {}
@PatchMapping("/employees/{id}/salary")
public ResponseEntity<Void> updateSalary(
        @PathVariable long id,
        @RequestBody UpdateSalaryRequest request) {
    if (request.salary() == null || request.salary().signum() < 0) {
        throw new ResponseStatusException(
            HttpStatus.BAD_REQUEST, "Salary must be zero or greater");
    }
    employeeService.updateSalary(id, request.salary());
    return ResponseEntity.noContent().build();
}
```

> **Interview point:** Use BigDecimal for monetary values rather than float or double.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='If an API updates the database successfully but the client receives a timeout, how would you handle the retry?', md=r'''
The client cannot know from the timeout alone whether the server completed the operation. For a retryable POST, use an idempotency key so the server can identify the same logical request and return the previously stored outcome. For PUT, design the operation so repeating the same representation has the same intended effect. Also use sensible timeouts, bounded retries, backoff, and transaction management.

```text
POST /api/payments
Idempotency-Key: payment-2026-00045
// Server-side approach:
// - Persist key + request fingerprint + processing status + result.
// - Enforce uniqueness on the key.
// - Return stored result for a repeated matching request.
// - Do not process the same logical payment twice.
```

> **Interview point:** Never blindly retry a non-idempotent operation such as a payment POST without duplicate protection.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='How would you design a REST API for bulk employee updates involving 10,000 records?', md=r'''
For a large bulk operation, accept a batch request or file through POST and usually process it asynchronously. Return 202 Accepted with a job ID. Validate records, process in controlled batches, use transactions at an appropriate batch boundary, and record per-record success or failure. Provide a status/result endpoint.

```java
public record BulkUpdateAccepted(String jobId) {}
@PostMapping("/employees/bulk-update")
public ResponseEntity<BulkUpdateAccepted> bulkUpdate(
        @RequestBody BulkEmployeeUpdateRequest request) {
    String jobId = bulkUpdateService.submit(request);
    return ResponseEntity.accepted()
        .body(new BulkUpdateAccepted(jobId));
}

@GetMapping("/employees/bulk-update/{jobId}")
public BulkJobStatus getBulkJob(@PathVariable String jobId) {
    return bulkUpdateService.getStatus(jobId);
}

// Worker/service outline:
// 1. Validate input and create a job record.
// 2. Process records in batches (for example, 500 at a time).
// 3. Capture row-level errors.
// 4. Update job status and expose a result report.
```

> **Interview point:** Consider request-size limits, pagination or file upload, rate limiting, retry strategy, partial failures, and observability.
'''),
]

UPDATES = [
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do heartbeat, session and poll timeouts differ?', md=r'''
`session.timeout.ms` relates to heartbeat-based failure detection. `max.poll.interval.ms` limits the time between poll calls; exceeding it can cause the consumer to leave the group and trigger reassignment.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How do delivery guarantees differ?', md=r'''
At-most-once: a record may be lost but is not reprocessed. At-least-once: records are not intentionally skipped but may be processed more than once. Exactly-once: supported transactional processing can atomically coordinate Kafka output records and consumed offsets. External side effects still need idempotency or transactional integration.
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='How would you configure a Spring Kafka listener?', md=r'''
Set bootstrap servers, producer serializers, consumer deserializers, group ID, offset reset behavior and acknowledgment/commit strategy. Configure security and error handling for production.

```properties
spring.kafka.bootstrap-servers=localhost:9092
spring.kafka.producer.acks=all
spring.kafka.producer.properties.enable.idempotence=true
spring.kafka.consumer.group-id=order-group
spring.kafka.consumer.enable-auto-commit=false
spring.kafka.consumer.auto-offset-reset=earliest
```
'''),
    dict(topic='messaging', src='Kafka Interview Questions (100+)', q='Kafka consumer concurrency', md=r'''
A consumer group is the logical set sharing partitions. Listener concurrency controls how many listener consumer containers/threads Spring creates. Active parallelism is still limited by assigned partitions.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What are keys?', md=r'''
Keys help React associate each sibling element with its previous identity as items move, appear or disappear. Use a stable data identifier, such as an employee ID. Keys must be unique among siblings, not globally. A key is special React metadata and is not passed to the component as an ordinary prop.

> **Interview point:** Pass id separately when a child needs it. Random keys cause remounting, and position based keys can attach input state to the wrong item.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='Props versus state?', md=r'''
Props are supplied by the owner of a component. State is memory owned by a component or a state store and changes through an update API. Both participate in rendering and should be treated as snapshots. Local state is suitable for an input draft; fetched employee data may belong in a server data cache.

> **Interview point:** Avoid copying props into state unless the UI intentionally needs an independent draft with a defined reset behavior.

| Aspect | Props | State |
|---|---|---|
| Owner | Parent or caller | Component or store |
| Update | Pass a new value | Call an update API |
| Treatment | Read only snapshot | Read only snapshot |
| Typical example | Selected employee ID | Unsaved name draft |
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='Client validation versus server validation?', md=r'''
Use client validation for quick feedback and server validation for authoritative rules. Check required fields, format, length and cross field constraints. Show errors next to their inputs, preserve the entered values, and focus or summarize errors accessibly. Browser required and type attributes can help simple forms.

> **Interview point:** A successful client validation is never permission to bypass backend validation or authorization.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='Rules of Hooks?', md=r'''
Hooks let function components use React features and reusable stateful logic. Call ordinary Hooks at the top level of a React component or custom Hook, never inside a loop, condition, nested callback or ordinary utility. Their consistent call order lets React associate each Hook with the correct state.

> **Interview point:** The use API has a specific conditional call exception; do not generalize that exception to `useState` or `useEffect`.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='When should useEffect be used?', md=r'''
`useEffect` synchronizes a component with an external system after a commit, such as a subscription, browser listener or network request. Its setup may return cleanup. Think in terms of starting and stopping synchronization, rather than placing every calculation or user event inside an effect.

> **Interview point:** Effects do not run during server rendering. Derive UI data during rendering and submit user actions in the appropriate handler.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='When useReducer?', md=r'''
`useReducer` is useful when several events update related state through explicit transitions. Dispatch describes what happened, and a pure reducer returns the next state. It centralizes behavior for workflows such as a cart or multistep editor. It is not inherently a global store and does not run effects for you.

> **Interview point:** Keep requests outside reducers. Reducers should return new state and handle unknown actions deliberately.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do you avoid unnecessary context renders?', md=r'''
`useContext` reads the nearest matching provider above the component. Consumers receive a new context value when the provider value changes under Object.is comparison. memo does not block a context update needed by a consumer. Splitting unrelated contexts and stabilizing a provider object can reduce avoidable updates.

> **Interview point:** For frequently changing large data, selector based subscriptions can be more appropriate than one enormous context.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='UseMemo versus useCallback?', md=r'''
`useMemo` caches a computed value. `useCallback` caches a function definition. memo wraps a component to let React skip a render when its props compare equal. They address related identity problems at different points in the tree. Local state updates and context changes can still require a memoized component to render.

> **Interview point:** Use a complete chain of reasoning: expensive child, stable props, and measured improvement. See "When use React memo?" for an example.

| API | Caches or compares | Typical use |
|---|---|---|
| `useMemo` | Calculated value | Expensive derived list |
| `useCallback` | Function identity | Callback to a memoized child |
| memo | Component props | Skip unchanged costly child render |
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What makes a good custom Hook?', md=r'''
A custom Hook is a function beginning with use that composes Hooks to reuse stateful logic. Each invocation has its own state unless it subscribes to a genuinely shared external source. Two `useCounter` calls create separate counters. Return a focused interface that hides resource setup and cleanup.

> **Interview point:** Reuse logic through Hooks; share state through lifted ownership, context or a store.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='When use React memo?', md=r'''
memo is useful when a child performs costly work and often receives unchanged props. By default, React compares each prop with Object.is. A new array, object or callback can defeat the comparison. memo is an optimization, not a promise to never render. A custom comparator must compare function props too.

```jsx
import { memo, useCallback, useState } from "react";

const AddButton = memo(function AddButton({ onAdd }) {
  return <button onClick={onAdd}>Add</button>;
});

function Counter() {
  const [count, setCount] = useState(0);
  const add = useCallback(() => setCount(c => c + 1), []);
  return <><output>{count}</output><AddButton onAdd={add} /></>;
}
```

> **Interview point:** Keep state local and simplify component boundaries before adding memoization everywhere.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is list virtualization?', md=r'''
Use React DevTools profiling and browser performance tools to locate expensive renders, long JavaScript tasks and slow network requests. For large data, combine server pagination or cursor loading with list virtualization when appropriate. Stabilize row identity and avoid recalculating unrelated work. Track user facing latency before and after a change.

> **Interview point:** Virtualization reduces mounted DOM rows. Pagination reduces transferred data. Memoization alone solves neither problem.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='Are Server Components the same as SSR?', md=r'''
Server Components run in a server or build environment and can access server resources while keeping their own implementation code out of the client bundle. They cannot use browser interaction state or effects. SSR describes producing HTML; Server Components describe where components execute and how their output is delivered. They can be used together.

> **Interview point:** Use framework supported tooling. A use client boundary marks the client module subtree; it does not mean those components can never be server rendered.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is code splitting?', md=r'''
lazy loads a component through dynamic import, and Suspense displays a fallback while a supported child suspends. Declare lazy outside component functions. Route or feature splitting can reduce initial download cost. Suspense does not automatically observe arbitrary fetch calls inside effects; network failure still needs appropriate error handling.

```jsx
import { lazy, Suspense } from "react";

const Reports = lazy(() => import("./Reports.jsx"));
function ReportsPage() {
  return <Suspense fallback={<p>Loading reports...</p>}>
    <Reports />
  </Suspense>;
}
```

> **Interview point:** The imported module normally needs a default component export. An error boundary should handle loading failure.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is an optimistic update?', md=r'''
`useOptimistic` displays a temporary projected state while an Action is pending. A pure reducer combines the confirmed state with an optimistic update. On success, update the confirmed source; on failure, preserve or restore confirmed data and show a useful error. This improves perceived latency for interactions such as likes.

> **Interview point:** Optimistic updates belong inside an Action or transition. Handle duplicate submissions and server rejection; temporary UI is not proof that data was saved.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='Context versus Redux?', md=r'''
Use local state for component owned UI, Context for values needed across a subtree, and a store when shared application state needs structured updates and selective subscriptions. Decide from ownership, update frequency, debugging needs and team complexity. Fetched server data has different needs from UI drafts and should not automatically be copied into every store.

> **Interview point:** A Redux choice needs a concrete requirement, not simply the size of the application.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is Redux?', md=r'''
A user interaction dispatches an action. Reducers calculate the next store state, subscribers are notified, and selectors supply relevant values to React components. Reducers must be pure. Middleware handles concerns such as asynchronous workflows and diagnostics. A Redux store is independent of React; React bindings connect it to components.

> **Interview point:** Avoid non serializable application state such as DOM nodes and open connections in ordinary Redux state.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What is server state?', md=r'''
Server state is remote, shared, can become stale and needs synchronization. Client state includes selected tabs, modal visibility and unsaved drafts. A query cache can manage loading, retries, deduplication and invalidation. Keep cache keys aligned with the actual query parameters and invalidate affected queries after mutations.

> **Interview point:** A successful mutation followed by an unchanged list often indicates missing cache invalidation rather than a React rendering defect.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='What should React component tests assert?', md=r'''
Test behavior visible to the user: rendering states, typing, submission, navigation and recovery from failures. Unit test pure business calculations and reducers. Use component integration tests for interactions, and a smaller end to end suite for critical journeys. Avoid asserting internal Hook calls or implementation details that can change without changing behavior.

> **Interview point:** Choose tests around risk: an expired session and a failed save are more useful than a large snapshot of every div.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How does React reduce XSS risk?', md=r'''
React normally escapes text rendered through JSX expressions, reducing accidental HTML injection in that context. It does not make every destination safe. Raw HTML through `dangerouslySetInnerHTML`, unsafe URLs and third party scripts still require careful handling. Sanitize permitted rich HTML with a maintained sanitizer and enforce a suitable content security policy.

> **Interview point:** Never render untrusted raw HTML just because it came from your API. The backend can also store attacker controlled content.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='Where should access tokens be stored?', md=r'''
Choose from the application threat model and backend architecture. A server managed session or backend for frontend with Secure HttpOnly cookies can keep credentials out of JavaScript, but needs appropriate CSRF controls. Browser storage can be read by injected JavaScript. Cookie flags and SameSite behavior must match the deployment.

> **Interview point:** Route guards improve navigation; server authorization protects data. Avoid presenting localStorage as universally secure token storage.
'''),
    dict(topic='frontend', src='React Interview Notes (100 questions)', q='How do you investigate a slow page?', md=r'''
Measure interaction latency and identify whether the bottleneck is network transfer, parsing, React rendering, DOM layout or an expensive calculation. Use server pagination or aggregation to reduce data, virtualization to reduce mounted rows, and suitable memoization for expensive unchanged subtrees. Keep input updates urgent and defer non essential result rendering. Move CPU heavy independent calculations to a worker when appropriate.

> **Interview point:** Give a measured before and after result, explain the bottleneck and state the tradeoff. A transition alone does not reduce the amount of data or calculation.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='Difference between GET vs POST?', md=r'''
GET is intended to retrieve a representation and is safe and idempotent. POST submits a representation or command for processing; it may create resources or trigger business operations and is not inherently idempotent. GET data is commonly expressed in the URL, while POST data is commonly sent in the request body.

```java
@GetMapping("/employees/{id}")
public EmployeeDto getEmployee(@PathVariable long id) {
    return employeeService.findById(id);
}

@PostMapping("/employees")
public ResponseEntity<EmployeeDto> create(@RequestBody CreateEmployeeRequest request) {
    EmployeeDto created = employeeService.create(request);
    return ResponseEntity.status(HttpStatus.CREATED).body(created);
}
```

> **Interview point:** POST is not automatically secure just because its data is in the body; use HTTPS and proper authorization.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='What is PUT versus PATCH in REST?', md=r'''
PUT generally replaces the state of the target resource with the representation supplied by the client. PATCH applies a partial modification. PUT is defined as idempotent. PATCH is not guaranteed to be idempotent, although a particular PATCH operation can be designed to be idempotent.

```java
// PUT: client supplies the complete replaceable representation.
@PutMapping("/employees/{id}")
public EmployeeDto replace(@PathVariable long id,
                           @RequestBody ReplaceEmployeeRequest request) {
    return employeeService.replace(id, request);
}

// PATCH: client supplies only the field(s) to change.
@PatchMapping("/employees/{id}/salary")
public EmployeeDto updateSalary(@PathVariable long id,
                                @RequestBody UpdateSalaryRequest request) {
    return employeeService.updateSalary(id, request.salary());
}
```

> **Interview point:** Be explicit about whether omitted fields are cleared, retained, or rejected.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='What is idempotency?', md=r'''
An operation is idempotent when making the same request one or more times has the same intended effect on server state as making it once. The response status or body can differ across requests; idempotency is about the intended effect, not identical responses.

```text
PUT /api/employees/101
{"name":"Asha","department":"Finance"}
// Sending the same PUT repeatedly leaves employee 101
// with the same intended values.
```

> **Interview point:** Idempotency is especially important when clients retry after network timeouts.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='How do you prevent duplicate POST processing?', md=r'''
If the endpoint is not designed for duplicate protection, the server may execute the operation multiple times. For example, it may create duplicate orders or charge a customer more than once. Network retries can happen when the client does not receive a response even though the server completed the first request.

```text
// Example request
POST /api/orders
Idempotency-Key: order-request-abc123
{"productId": 55, "quantity": 1}
// A repeated request with the same key should reuse
// the original order result, not create another order.
```

> **Interview point:** Distinguish a client retry from a genuinely new business request. Use idempotency keys or business uniqueness rules.
'''),
    dict(topic='rest-api', src='REST API & HTTP Methods (20 Q&A)', q='HTTP status codes commonly used in REST API responses?', md=r'''
| Code | Meaning | Typical use |
|---|---|---|
| 200 OK | Request succeeded | Return a response representation |
| 201 Created | Resource created | Successful resource creation; often include Location |
| 202 Accepted | Accepted, not completed | Background or asynchronous processing |
| 204 No Content | Succeeded, no response body | Successful update/action with no representation |
| 400 Bad Request | Invalid request | Validation or malformed input |
| 401 Unauthorized | Authentication required/failed | Missing or invalid credentials |
| 403 Forbidden | Not allowed | Authenticated caller lacks permission |
| 404 Not Found | Resource not found | Unknown resource identifier |
| 409 Conflict | Conflict with current state | Duplicate key or business-state conflict |
| 500 Internal Server Error | Unexpected server failure | Unhandled server-side error |
'''),
]

SOURCES = [('Kafka Interview Questions (100+)', 112), ('React Interview Notes (100 questions)', 100), ('REST API & HTTP Methods (20 Q&A)', 20),
           ('Java 8 Stream API question bank', 85), ('Executor framework question bank', 50), ('Advanced question bank', 56), ('Project interview answers', 135), ('Hibernate and Struts bank', 49)]
