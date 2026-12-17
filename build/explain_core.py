"""Clear explanations for core Java questions the person asked about.
Format per entry: q (question text as it appears in the notes), aka (other wordings),
topic (used only if no question matches), md (markdown-ish: paragraphs, - lists, ### sub-heads,
``` code, | tables, > callouts), optional anim."""

ENTRIES = [

dict(topic='core-java', anim='hashmap',
     q='What is the equals() and hashCode() contract in Java?',
     aka=['Why equals and hashCode must be overridden together',
          'Why override hashCode when equals is overridden?',
          'How are equals() and hashCode() related?',
          'equals and hashcode contract in java', 'equals and hashcode contract'],
     md='''
**One-line answer:** if two objects are **equal** according to `equals()`, they **must return the same** `hashCode()`. The reverse is not required: two different objects may share a hash code (a collision).

### Why the contract exists
Hash-based collections (`HashMap`, `HashSet`, `ConcurrentHashMap`) find an object in two steps:
1. `hashCode()` picks the **bucket**.
2. `equals()` finds the exact key **inside** that bucket.

If equal objects had different hash codes, step 1 would look in the wrong bucket and step 2 would never run, so the collection could not find the object.

### The rules of equals()
- **Reflexive:** `a.equals(a)` is true.
- **Symmetric:** if `a.equals(b)` then `b.equals(a)`.
- **Transitive:** if `a.equals(b)` and `b.equals(c)` then `a.equals(c)`.
- **Consistent:** the result does not change while the fields used in it do not change.
- **Null:** `a.equals(null)` is always false.

### The rules of hashCode()
- Equal objects give **equal** hash codes (mandatory).
- The same object gives the same hash code while its fields do not change.
- Unequal objects *should* give different hash codes, for good performance (not mandatory).

### What goes wrong if you override only equals()

```java
class Employee {
    String id;
    Employee(String id) { this.id = id; }

    @Override public boolean equals(Object o) {
        return o instanceof Employee e && id.equals(e.id);
    }
    // hashCode() NOT overridden -> uses Object's identity hash
}

Set<Employee> set = new HashSet<>();
set.add(new Employee("E1"));
set.add(new Employee("E1"));
System.out.println(set.size());                       // 2  (duplicate!)
System.out.println(set.contains(new Employee("E1"))); // false
```

The two objects are equal, but they have different identity hash codes, so they land in different buckets and the set never compares them.

### The correct implementation

```java
final class Employee {
    private final String id;
    private final String dept;

    @Override public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Employee e)) return false;
        return id.equals(e.id) && dept.equals(e.dept);
    }

    @Override public int hashCode() {
        return Objects.hash(id, dept);   // use the SAME fields as equals()
    }
}
// Java 16+: a record generates both correctly
record EmployeeKey(String id, String dept) {}
```

| Situation | Result |
|---|---|
| equals and hashCode both overridden on the same fields | Works correctly |
| only equals overridden | Duplicates in HashSet; get() returns null for an equal key |
| only hashCode overridden | Same bucket, but equals uses identity, so still treated as different |
| hashCode uses a mutable field that later changes | Object is "lost" inside the HashMap (stored in the old bucket) |

> **Interview tips:** use the same fields in both methods; prefer immutable fields for keys; `Objects.hash()` or a `record` is the simplest safe choice; and a constant `hashCode()` (e.g. `return 1`) is legal but turns the map into one long list (slow).
'''),

dict(topic='concurrency',
     q='What is CompletableFuture?',
     aka=['CompletableFuture', 'Explain CompletableFuture'],
     md='''
**One-line answer:** `CompletableFuture` (Java 8) is a `Future` you can **chain and combine** without blocking. You describe *what to do when the result arrives*, and the work runs on another thread.

### Why it was added
The old `Future` only has `get()`, which **blocks** the calling thread. You cannot attach a callback, combine two futures, or handle errors cleanly. `CompletableFuture` adds all of that.

### Creating one
| Method | Use |
|---|---|
| `supplyAsync(() -> value)` | Run a task that **returns** a value |
| `runAsync(() -> {...})` | Run a task with **no** result |
| `completedFuture(value)` | Already-finished future (tests, caches) |
| `new CompletableFuture<>()` + `complete(v)` | Complete it yourself (callbacks, bridging) |

By default the async methods use `ForkJoinPool.commonPool()`. For blocking I/O (DB, HTTP) pass **your own executor**.

### Chaining methods
| Method | Like | What it does |
|---|---|---|
| `thenApply(f)` | `map` | Transform the result |
| `thenAccept(c)` | `forEach` | Consume the result, return nothing |
| `thenRun(r)` | | Run something after, ignoring the result |
| `thenCompose(f)` | `flatMap` | Next step is itself async (returns a CompletableFuture) |
| `thenCombine(other, f)` | zip | Wait for **two** futures, merge their results |
| `allOf(...)` | | Wait for **all** futures |
| `anyOf(...)` | | First one to finish wins |

### Real example: build an order page from 3 services in parallel

```java
ExecutorService pool = Executors.newFixedThreadPool(10);

CompletableFuture<User>    user    = CompletableFuture.supplyAsync(() -> userClient.get(id), pool);
CompletableFuture<List<Order>> orders = CompletableFuture.supplyAsync(() -> orderClient.list(id), pool);
CompletableFuture<Wallet>  wallet  = CompletableFuture.supplyAsync(() -> walletClient.get(id), pool);

CompletableFuture<Dashboard> page = CompletableFuture.allOf(user, orders, wallet)
        .thenApply(v -> new Dashboard(user.join(), orders.join(), wallet.join()))
        .orTimeout(2, TimeUnit.SECONDS)                       // Java 9+
        .exceptionally(ex -> Dashboard.partial(id));          // fallback

Dashboard d = page.join();   // total time ~ slowest call, not the sum
```

### Error handling
| Method | Runs when | Can change the result? |
|---|---|---|
| `exceptionally(ex -> fallback)` | only on failure | Yes, returns a fallback |
| `handle((res, ex) -> ...)` | always | Yes |
| `whenComplete((res, ex) -> ...)` | always | No (logging, metrics) |

Exceptions are wrapped in `CompletionException`. `join()` throws it unchecked; `get()` throws checked `ExecutionException`.

### thenApply vs thenApplyAsync
- `thenApply`: runs on the thread that completed the previous stage (or the caller if already done).
- `thenApplyAsync`: always submits to an executor (common pool, or the one you pass).

> **Interview tips:** use your own thread pool for I/O; always add a timeout (`orTimeout` / `completeOnTimeout`); `thenCompose` avoids `CompletableFuture<CompletableFuture<T>>`; `cancel(true)` does **not** interrupt the running task; and in Spring, `@Async` methods can return `CompletableFuture<T>`.
'''),

dict(topic='concurrency',
     q='What is Future versus CompletableFuture?',
     aka=['Future vs CompletableFuture', 'Difference between Future and CompletableFuture'],
     md='''
| | Future (Java 5) | CompletableFuture (Java 8) |
|---|---|---|
| Get the result | `get()` blocks | `join()`/`get()`, or a non-blocking callback |
| Callbacks | No | `thenApply`, `thenAccept`, `thenRun` |
| Combine futures | No | `thenCombine`, `thenCompose`, `allOf`, `anyOf` |
| Error handling | Only via `ExecutionException` from `get()` | `exceptionally`, `handle`, `whenComplete` |
| Complete manually | No | `complete(v)`, `completeExceptionally(ex)` |
| Timeouts | `get(timeout)` only | `orTimeout`, `completeOnTimeout` (Java 9+) |

```java
// Future: the caller thread waits here
Future<Price> f = executor.submit(() -> priceService.get(sku));
Price p = f.get();                              // blocked

// CompletableFuture: describe the pipeline, nobody waits
CompletableFuture.supplyAsync(() -> priceService.get(sku), executor)
        .thenApply(Price::withTax)
        .thenAccept(cart::show)
        .exceptionally(ex -> { log.error("price failed", ex); return null; });
```

> **Interview line:** Future is a placeholder you must poll or block on; CompletableFuture is a pipeline you can transform, combine and recover, which is why it is used for parallel service calls.
'''),

dict(topic='concurrency',
     q='CompletableFuture exception handling',
     aka=['How do you handle exceptions in CompletableFuture?'],
     md='''
There are three methods. Pick by **when** they run and whether they **change** the result.

| Method | Runs | Returns |
|---|---|---|
| `exceptionally(ex -> fallback)` | only if the stage failed | a fallback value |
| `handle((result, ex) -> ...)` | always | a new value (success or failure) |
| `whenComplete((result, ex) -> ...)` | always | the **same** result/exception (side effects only) |

```java
CompletableFuture.supplyAsync(() -> paymentClient.charge(req), pool)
    .whenComplete((r, ex) -> metrics.record(ex == null))     // log/metrics, no change
    .handle((r, ex) -> ex == null ? r : PaymentResult.pending(req.id()))
    .thenAccept(this::save);
```

Key points:
- A failure **skips** the following `thenApply`/`thenAccept` stages until an error handler.
- The exception arrives wrapped in `CompletionException`; use `ex.getCause()` for the real one.
- `join()` throws `CompletionException` (unchecked); `get()` throws `ExecutionException` (checked).
- With `allOf`, check each future: one failure makes `allOf` fail, but the others still run.
'''),

dict(topic='concurrency',
     q='Does cancel(true) interrupt CompletableFuture work?',
     md='''
**No.** For `CompletableFuture`, `cancel(true)` only completes the future with a `CancellationException`. The `mayInterruptIfRunning` flag is **ignored**, so the task that is already running keeps running on its thread.

```java
CompletableFuture<Report> f = CompletableFuture.supplyAsync(this::buildReport, pool);
f.cancel(true);
f.isCancelled();   // true, and dependants fail with CancellationException
// ...but buildReport() is still running in the pool
```

How to really stop the work:
- Check a flag or `Thread.currentThread().isInterrupted()` inside the task, and stop cooperatively.
- Or submit with `ExecutorService.submit()` and cancel the returned `Future` (that one **does** interrupt).
- Use `orTimeout()` so callers stop waiting, even though the task itself is not killed.
'''),

dict(topic='concurrency',
     q='ExecutorService versus CompletableFuture and default execution',
     md='''
**ExecutorService** is the **thread pool** that runs tasks. **CompletableFuture** is the **result object and pipeline** that describes what happens after a task finishes. They work together: you pass an executor to `supplyAsync`.

| | ExecutorService | CompletableFuture |
|---|---|---|
| What it is | A pool of worker threads | A composable async result |
| Returns | `Future<T>` (blocking `get()`) | `CompletableFuture<T>` (callbacks) |
| Chaining/combining | No | Yes |
| Must be shut down | Yes, `shutdown()` | No (the pool it uses might) |

**Default execution:** `supplyAsync(task)` without an executor uses `ForkJoinPool.commonPool()`. That pool has about *CPU cores - 1* threads and is shared with parallel streams, so blocking I/O there can starve the whole JVM.

```java
ExecutorService io = Executors.newFixedThreadPool(50);          // or virtual threads (Java 21):
// ExecutorService io = Executors.newVirtualThreadPerTaskExecutor();
CompletableFuture.supplyAsync(() -> restClient.call(), io);      // always pass it for I/O
```
'''),
]
