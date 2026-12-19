"""Java Stream API questions: concepts, traps and coding exercises (written for the site).
Examples assume: record Employee(String name, String dept, double salary, int age, String city) {}"""

T = 'java8'

ITEMS = [
    # ------------------------------------------------------------- concepts
    dict(topic=T, q='Stream API: what is a stream, and how is it different from a collection?', md='''
| Collection | Stream |
|---|---|
| stores data | a pipeline of operations over a source; stores nothing |
| eager, can be iterated many times | **lazy**, consumed **once** |
| external iteration (for loop) | internal iteration |
| modify elements (add/remove) | does not modify the source; produces a new result |

Pipeline = **source** → zero or more **intermediate** ops (lazy, return a Stream) → one **terminal** op (triggers execution).

```java
List<String> names = employees.stream()          // source
        .filter(e -> e.salary() > 50_000)       // intermediate
        .map(Employee::name)                    // intermediate
        .toList();                              // terminal
```
'''),
    dict(topic=T, q='Stream API: what does "lazy evaluation" mean? Show it with an example.', md='''
Intermediate operations do nothing until a terminal operation runs. Elements then flow **one at a time** through the whole pipeline (vertical processing), and short-circuiting ops can stop early.

```java
Stream.of("a", "bb", "ccc", "dddd")
      .filter(s -> { System.out.println("filter " + s); return s.length() > 1; })
      .map(s -> { System.out.println("map " + s); return s.toUpperCase(); })
      .findFirst();
// filter a, filter bb, map bb   -> stops: "ccc" and "dddd" are never touched
```

Without `findFirst()` (no terminal op) nothing is printed at all.
'''),
    dict(topic=T, q='Stream API: list intermediate vs terminal operations, and stateless vs stateful ones.', md='''
| Intermediate (lazy) | Terminal (eager) |
|---|---|
| filter, map, flatMap, mapToInt, peek | forEach, collect, toList, reduce |
| distinct, sorted, limit, skip | count, min, max, sum, average |
| takeWhile, dropWhile, mapMulti | anyMatch, allMatch, noneMatch, findFirst, findAny |

- **Stateless**: filter, map, flatMap — each element handled alone.
- **Stateful**: sorted, distinct, limit, skip — need to see other elements; `sorted` buffers the whole stream (bad for infinite streams, costly in parallel).
- **Short-circuiting**: limit, findFirst, findAny, anyMatch, allMatch, noneMatch, takeWhile.
'''),
    dict(topic=T, q='Stream API: map vs flatMap — explain with an example.', md='''
- `map`: one input → one output (`Stream<List<String>>` stays nested).
- `flatMap`: one input → a stream of 0..n outputs, then **flattened** into one stream.

```java
List<List<Integer>> nested = List.of(List.of(1, 2), List.of(3), List.of());
List<Integer> flat = nested.stream().flatMap(List::stream).toList();   // [1, 2, 3]

// all distinct words in a list of sentences
List<String> words = lines.stream()
        .flatMap(l -> Arrays.stream(l.split("\\\\s+")))
        .map(String::toLowerCase).distinct().toList();
```

`Optional.flatMap` is the same idea: avoids `Optional<Optional<T>>`.
'''),
    dict(topic=T, q='Stream API: findFirst vs findAny, and anyMatch vs allMatch vs noneMatch on an empty stream.', md='''
- `findFirst()` returns the first in encounter order; `findAny()` may return any element — faster in parallel streams.
- On an **empty** stream: `anyMatch` → false, `allMatch` → **true** (vacuous truth), `noneMatch` → true.

```java
Stream.<Integer>empty().allMatch(x -> x > 100);   // true
```
'''),
    dict(topic=T, q='Stream API: what is reduce? Explain identity, accumulator and combiner.', md='''
`reduce` combines all elements into one value.

```java
int sum = nums.stream().reduce(0, Integer::sum);                     // identity + accumulator
Optional<Integer> max = nums.stream().reduce(Integer::max);           // no identity -> Optional
int totalLen = words.stream().reduce(0, (acc, w) -> acc + w.length(), Integer::sum);  // + combiner
```

- **Identity** must be neutral (`0` for +, `1` for *, `""` for concat). A wrong identity gives wrong results in parallel (e.g. identity 10 is added once per chunk).
- The **combiner** merges partial results of parallel chunks; the accumulator must be associative.
- For mutable containers use `collect`, not `reduce`.
'''),
    dict(topic=T, q='Stream API: collect vs reduce — when do you use which?', md='''
- `reduce`: **immutable** combination (sum, max, concatenation of immutable values). Creates new values each step.
- `collect`: **mutable reduction** into a container (List, Map, StringBuilder) — efficient and safe in parallel because each thread gets its own container.

```java
String joined = names.stream().collect(Collectors.joining(", ", "[", "]"));
ArrayList<String> list = names.stream().collect(ArrayList::new, ArrayList::add, ArrayList::addAll);
```
'''),
    dict(topic=T, q='Stream API: toList() vs collect(Collectors.toList()) vs Collectors.toUnmodifiableList().', md='''
| Call | Mutable? | Nulls allowed? | Since |
|---|---|---|---|
| `collect(Collectors.toList())` | in practice ArrayList (not guaranteed) | yes | 8 |
| `collect(Collectors.toUnmodifiableList())` | no | **no** (NPE) | 10 |
| `stream.toList()` | **no** (unmodifiable) | yes | 16 |

> Trap: code that does `.toList()` and then `list.add(x)` throws `UnsupportedOperationException`.
'''),
    dict(topic=T, q='Stream API: Collectors.toMap throws IllegalStateException: Duplicate key. Why and how do you fix it?', md='''
`toMap(keyFn, valueFn)` fails when two elements give the same key. Pass a **merge function** (and optionally a map supplier).

```java
Map<String, Double> salaryByName = employees.stream()
    .collect(Collectors.toMap(Employee::name, Employee::salary,
                              (a, b) -> a,                    // keep first (or Double::sum, Math::max ...)
                              LinkedHashMap::new));           // keep insertion order
```

Also: `toMap` throws NPE if a **value** is null (HashMap.merge). Filter nulls first or use `groupingBy`.
'''),
    dict(topic=T, q='Stream API: explain groupingBy with downstream collectors (counting, summing, mapping, maxBy).', md='''
```java
Map<String, Long> countByDept = emps.stream().collect(groupingBy(Employee::dept, counting()));

Map<String, Double> avgSalary = emps.stream().collect(groupingBy(Employee::dept, averagingDouble(Employee::salary)));

Map<String, List<String>> namesByDept = emps.stream()
        .collect(groupingBy(Employee::dept, mapping(Employee::name, toList())));

Map<String, Optional<Employee>> topPerDept = emps.stream()
        .collect(groupingBy(Employee::dept, maxBy(comparingDouble(Employee::salary))));

Map<String, Map<String, Long>> byDeptThenCity = emps.stream()
        .collect(groupingBy(Employee::dept, TreeMap::new, groupingBy(Employee::city, counting())));
```

- Result is a `HashMap` by default; pass `TreeMap::new` for sorted keys.
- `groupingByConcurrent` for parallel streams.
'''),
    dict(topic=T, q='Stream API: partitioningBy vs groupingBy.', md='''
- `partitioningBy(predicate)` → always a `Map<Boolean, ...>` with **both** keys `true` and `false` present (even if empty).
- `groupingBy(classifier)` → any key type; only keys that appear.

```java
Map<Boolean, List<Integer>> evenOdd = nums.stream().collect(partitioningBy(n -> n % 2 == 0));
Map<Boolean, Long> highEarners = emps.stream().collect(partitioningBy(e -> e.salary() > 1e5, counting()));
```
'''),
    dict(topic=T, q='Stream API: how does sorting work? Sort employees by department, then salary descending, then name.', md='''
```java
List<Employee> sorted = emps.stream()
    .sorted(Comparator.comparing(Employee::dept)
            .thenComparing(Employee::salary, Comparator.reverseOrder())
            .thenComparing(Employee::name))
    .toList();

// nulls safely
list.stream().sorted(Comparator.nullsLast(Comparator.naturalOrder()));
```

- `sorted()` without a comparator needs `Comparable` elements, else `ClassCastException`.
- Use `comparingInt/Double` to avoid boxing.
'''),
    dict(topic=T, q='Stream API: what are primitive streams (IntStream, LongStream, DoubleStream) and why use them?', md='''
They avoid boxing `Integer` objects and add numeric ops: `sum`, `average`, `range`, `summaryStatistics`.

```java
int total = emps.stream().mapToInt(Employee::age).sum();
OptionalDouble avg = IntStream.rangeClosed(1, 100).average();
IntSummaryStatistics st = nums.stream().mapToInt(Integer::intValue).summaryStatistics(); // min max avg sum count
List<Integer> boxed = IntStream.range(0, 5).boxed().toList();
```
'''),
    dict(topic=T, q='Stream API: can you reuse a stream? What happens?', md='''
No. A stream can be consumed once; a second terminal op throws `IllegalStateException: stream has already been operated upon or closed`.

```java
Supplier<Stream<String>> s = () -> names.stream();
long n = s.get().count();
List<String> l = s.get().toList();      // new stream each time
```
'''),
    dict(topic=T, q='Stream API: what is peek used for, and what is the trap?', md='''
`peek` is meant for **debugging** (look at elements as they pass). Traps:
- It runs only if a terminal op pulls the element (lazy), and may be skipped entirely: since Java 9 `count()` may not run the pipeline if the size is known.
- Do not use it for side effects like saving to a DB.

```java
List.of(1, 2, 3).stream().peek(System.out::println).count();   // may print nothing
```
'''),
    dict(topic=T, q='Stream API: Java 9+ additions — takeWhile, dropWhile, iterate with predicate, ofNullable, mapMulti, teeing.', md='''
```java
Stream.of(1, 2, 3, 10, 4).takeWhile(n -> n < 5).toList();   // [1, 2, 3]  (stops at first false)
Stream.of(1, 2, 3, 10, 4).dropWhile(n -> n < 5).toList();   // [10, 4]
Stream.iterate(1, n -> n <= 100, n -> n * 2).toList();       // finite iterate (9)
Stream.ofNullable(maybeNull).count();                         // 0 or 1 (9)
Stream.of(1, 2).<Integer>mapMulti((n, sink) -> { sink.accept(n); sink.accept(-n); }).toList(); // (16)

// teeing (12): two collectors, then merge
double range = nums.stream().collect(Collectors.teeing(
        Collectors.minBy(Integer::compare), Collectors.maxBy(Integer::compare),
        (min, max) -> max.get() - min.get()));
```
'''),
    dict(topic=T, q='Stream API: parallel streams — how do they work and when should you NOT use them?', md='''
`parallelStream()` splits the source with a **Spliterator** and runs chunks on the common **ForkJoinPool** (cores − 1 threads), then combines results.

### Avoid when
- Small data or cheap per-element work (overhead > gain).
- Blocking I/O (DB/HTTP) inside — it starves the shared common pool for the whole JVM.
- Source splits badly (`LinkedList`, `Stream.iterate`, I/O lines).
- Ordered ops like `findFirst`, `limit`, `sorted` on large data.
- Shared mutable state (`list.add` into an ArrayList → lost elements / exceptions).

### OK when
Large in-memory arrays/ArrayLists, CPU-heavy, stateless, associative operations. **Measure** with JMH.

```java
// custom pool (common trick; not officially documented behaviour)
ForkJoinPool pool = new ForkJoinPool(4);
long n = pool.submit(() -> data.parallelStream().filter(this::heavy).count()).get();
```
'''),
    dict(topic=T, q='Scenario: A parallel stream adds results into an ArrayList and you get missing elements or ArrayIndexOutOfBoundsException. Why?', md='''
`ArrayList` is not thread-safe; several ForkJoin threads call `add` at the same time.

```java
List<Integer> out = new ArrayList<>();
nums.parallelStream().map(x -> x * 2).forEach(out::add);          // wrong

List<Integer> out = nums.parallelStream().map(x -> x * 2).toList(); // right: let the stream collect
```

Rule: no side effects on shared state from lambdas; use `collect`/`toList`/`reduce`.
'''),
    dict(topic=T, q='Stream API: why must variables used in a lambda be effectively final?', md='''
A lambda captures the **value** of local variables, and may run later or on another thread. Allowing changes would cause races and confusing behaviour, so Java requires captured locals to be final or effectively final.

```java
int count = 0;
list.forEach(x -> count++);          // compile error
long count = list.stream().count(); // do this instead
AtomicInteger c = new AtomicInteger(); list.forEach(x -> c.incrementAndGet()); // works but avoid in streams
```

Fields and array elements can be changed (no compile error) but you then own the thread-safety.
'''),
    dict(topic=T, q='Stream API: how do you handle checked exceptions inside lambdas?', md='''
Functional interfaces like `Function` do not declare checked exceptions.

```java
// 1. wrap in an unchecked exception
files.stream().map(p -> {
    try { return Files.readString(p); }
    catch (IOException e) { throw new UncheckedIOException(e); }
}).toList();

// 2. helper that wraps
static <T, R> Function<T, R> unchecked(ThrowingFunction<T, R> f) {
    return t -> { try { return f.apply(t); } catch (Exception e) { throw new RuntimeException(e); } };
}
interface ThrowingFunction<T, R> { R apply(T t) throws Exception; }

// 3. return a result type (Optional / Either) and filter failures
```
'''),
    dict(topic=T, q='Stream API: is a stream always faster than a for loop?', md='''
No. For small collections and simple work a loop is often faster (no lambda/pipeline overhead). Streams win on **readability** and on easy parallelism for large CPU-bound work. Choose by clarity first, measure hot paths.
'''),
    dict(topic=T, q='Stream API: how do you create streams? List all common sources.', md='''
```java
list.stream();  set.parallelStream();  map.entrySet().stream();
Arrays.stream(arr);  Arrays.stream(arr, 1, 3);
Stream.of("a", "b");  Stream.empty();  Stream.ofNullable(x);
IntStream.range(0, 10);  IntStream.rangeClosed(1, 10);
Stream.iterate(0, n -> n + 2).limit(5);  Stream.generate(Math::random).limit(3);
"hello".chars();  Pattern.compile(",").splitAsStream("a,b");
Files.lines(path);   // close it: try-with-resources
new Random().ints(5, 0, 100);
Stream.concat(s1, s2);
```
'''),
    dict(topic=T, q='Stream API: Optional — correct and incorrect usage.', md='''
```java
String city = findUser(id)
        .map(User::address).map(Address::city)
        .filter(c -> !c.isBlank())
        .orElse("UNKNOWN");

User u = findUser(id).orElseThrow(() -> new NotFoundException(id));
findUser(id).ifPresentOrElse(this::send, this::logMissing);
```

- `orElse(x)` always evaluates `x`; use `orElseGet(() -> expensive())` for costly defaults.
- Do not call `get()` without checking; do not use Optional for fields, parameters or collections (return empty list instead).
'''),
    # ------------------------------------------------------------- coding exercises
    dict(topic=T, q='Stream coding: find the second highest salary (handle duplicates and ties).', md='''
```java
Optional<Double> second = emps.stream()
        .map(Employee::salary).distinct()
        .sorted(Comparator.reverseOrder())
        .skip(1).findFirst();

// employees earning the second highest salary (ties included)
List<Employee> who = second.map(s -> emps.stream().filter(e -> e.salary() == s).toList())
                           .orElse(List.of());
```

`distinct()` matters: without it, two people with the top salary make "second" equal to the first.
'''),
    dict(topic=T, q='Stream coding: highest paid employee in each department, and top 2 per department.', md='''
```java
Map<String, Employee> top = emps.stream().collect(Collectors.toMap(
        Employee::dept, e -> e,
        BinaryOperator.maxBy(Comparator.comparingDouble(Employee::salary))));

Map<String, List<Employee>> top2 = emps.stream().collect(Collectors.groupingBy(Employee::dept,
        Collectors.collectingAndThen(Collectors.toList(), l -> l.stream()
                .sorted(Comparator.comparingDouble(Employee::salary).reversed())
                .limit(2).toList())));
```
'''),
    dict(topic=T, q='Stream coding: count occurrences of each character / word in a string.', md='''
```java
Map<Character, Long> charCount = s.chars()
        .mapToObj(c -> (char) c)
        .collect(Collectors.groupingBy(Function.identity(), LinkedHashMap::new, Collectors.counting()));

Map<String, Long> wordCount = Arrays.stream(text.toLowerCase().split("\\\\W+"))
        .filter(w -> !w.isBlank())
        .collect(Collectors.groupingBy(w -> w, Collectors.counting()));
```
'''),
    dict(topic=T, q='Stream coding: first non-repeating and first repeating character in a string.', md='''
```java
Map<Character, Long> freq = s.chars().mapToObj(c -> (char) c)
        .collect(Collectors.groupingBy(Function.identity(), LinkedHashMap::new, Collectors.counting()));

Optional<Character> firstNonRepeating = freq.entrySet().stream()
        .filter(e -> e.getValue() == 1).map(Map.Entry::getKey).findFirst();

Set<Character> seen = new HashSet<>();
Optional<Character> firstRepeating = s.chars().mapToObj(c -> (char) c)
        .filter(c -> !seen.add(c)).findFirst();     // sequential stream only
```

`LinkedHashMap` keeps the original order; a plain `HashMap` would give a wrong "first".
'''),
    dict(topic=T, q='Stream coding: find duplicate elements in a list.', md='''
```java
Set<Integer> seen = new HashSet<>();
Set<Integer> dups = nums.stream().filter(n -> !seen.add(n)).collect(Collectors.toSet());

// side-effect free version
Set<Integer> dups2 = nums.stream()
        .collect(Collectors.groupingBy(Function.identity(), Collectors.counting()))
        .entrySet().stream().filter(e -> e.getValue() > 1)
        .map(Map.Entry::getKey).collect(Collectors.toSet());
```
'''),
    dict(topic=T, q='Stream coding: common stream one-liners (even numbers, squares, sum, max, distinct sorted, join).', md='''
```java
List<Integer> evens   = nums.stream().filter(n -> n % 2 == 0).toList();
List<Integer> squares = nums.stream().map(n -> n * n).toList();
int sum               = nums.stream().mapToInt(Integer::intValue).sum();
int max               = nums.stream().max(Integer::compare).orElseThrow();
List<Integer> uniq    = nums.stream().distinct().sorted().toList();
String csv            = nums.stream().map(String::valueOf).collect(Collectors.joining(","));
long startsWithA      = names.stream().filter(n -> n.startsWith("A")).count();
List<String> upper    = names.stream().map(String::toUpperCase).toList();
double avg            = nums.stream().mapToInt(i -> i).average().orElse(0);
```
'''),
    dict(topic=T, q='Stream coding: reverse a string, check palindrome, and reverse each word.', md='''
```java
String rev = IntStream.range(0, s.length()).mapToObj(i -> String.valueOf(s.charAt(s.length() - 1 - i)))
        .collect(Collectors.joining());

boolean pal = IntStream.range(0, s.length() / 2)
        .allMatch(i -> s.charAt(i) == s.charAt(s.length() - 1 - i));

String eachWord = Arrays.stream(s.split(" "))
        .map(w -> new StringBuilder(w).reverse().toString())
        .collect(Collectors.joining(" "));
```
'''),
    dict(topic=T, q='Stream coding: group anagrams, and find the longest string in a list.', md='''
```java
Collection<List<String>> anagrams = words.stream().collect(Collectors.groupingBy(w -> {
    char[] c = w.toCharArray(); Arrays.sort(c); return new String(c);
})).values();

Optional<String> longest = words.stream().max(Comparator.comparingInt(String::length));
```
'''),
    dict(topic=T, q='Stream coding: merge two lists without duplicates, intersection, and difference.', md='''
```java
List<Integer> union = Stream.concat(a.stream(), b.stream()).distinct().toList();

Set<Integer> bSet = new HashSet<>(b);
List<Integer> common = a.stream().filter(bSet::contains).distinct().toList();
List<Integer> onlyA  = a.stream().filter(x -> !bSet.contains(x)).toList();
```

Convert to a `HashSet` first; `b.contains` on a List makes it O(n·m).
'''),
    dict(topic=T, q='Stream coding: sort a Map by value (descending) and get the top N entries.', md='''
```java
LinkedHashMap<String, Integer> sorted = map.entrySet().stream()
        .sorted(Map.Entry.<String, Integer>comparingByValue().reversed())
        .limit(3)
        .collect(Collectors.toMap(Map.Entry::getKey, Map.Entry::getValue, (x, y) -> x, LinkedHashMap::new));
```

Collect into `LinkedHashMap`, otherwise a `HashMap` loses the order.
'''),
    dict(topic=T, q='Stream coding: flatten a list of employees\' skills and count each skill; most frequent element.', md='''
```java
Map<String, Long> skillCount = emps.stream()
        .flatMap(e -> e.skills().stream())
        .collect(Collectors.groupingBy(s -> s, Collectors.counting()));

Optional<String> mostCommon = skillCount.entrySet().stream()
        .max(Map.Entry.comparingByValue()).map(Map.Entry::getKey);
```
'''),
    dict(topic=T, q='Stream coding: split a list into chunks / batches of size N, and pair elements with their index.', md='''
```java
int n = 3;
List<List<Integer>> chunks = IntStream.range(0, (list.size() + n - 1) / n)
        .mapToObj(i -> list.subList(i * n, Math.min(list.size(), (i + 1) * n)))
        .toList();

IntStream.range(0, names.size())
        .mapToObj(i -> i + ": " + names.get(i))
        .forEach(System.out::println);
```
'''),
    dict(topic=T, q='Stream coding: Fibonacci, primes, factorial and sum of digits with streams.', md='''
```java
List<Long> fib = Stream.iterate(new long[]{0, 1}, f -> new long[]{f[1], f[0] + f[1]})
        .limit(10).map(f -> f[0]).toList();

List<Integer> primes = IntStream.rangeClosed(2, 50)
        .filter(x -> IntStream.rangeClosed(2, (int) Math.sqrt(x)).noneMatch(d -> x % d == 0))
        .boxed().toList();

long fact = LongStream.rangeClosed(1, 10).reduce(1, (a, b) -> a * b);
int digitSum = String.valueOf(12345).chars().map(Character::getNumericValue).sum();
```
'''),
    dict(topic=T, q='Stream coding: employees grouped by city with average age, and names of employees older than 30 sorted.', md='''
```java
Map<String, Double> avgAgeByCity = emps.stream()
        .collect(Collectors.groupingBy(Employee::city, Collectors.averagingInt(Employee::age)));

List<String> olderNames = emps.stream()
        .filter(e -> e.age() > 30)
        .map(Employee::name).sorted().toList();

DoubleSummaryStatistics stats = emps.stream().mapToDouble(Employee::salary).summaryStatistics();
```
'''),
    dict(topic=T, q='Stream coding: convert List to Map, Map to List, and invert a Map.', md='''
```java
Map<Integer, Employee> byId = emps.stream().collect(Collectors.toMap(Employee::id, Function.identity()));
List<String> keys = map.keySet().stream().sorted().toList();
List<String> pairs = map.entrySet().stream().map(e -> e.getKey() + "=" + e.getValue()).toList();

Map<Integer, List<String>> inverted = map.entrySet().stream()
        .collect(Collectors.groupingBy(Map.Entry::getValue,
                 Collectors.mapping(Map.Entry::getKey, Collectors.toList())));
```
'''),
    dict(topic=T, q='Scenario: A report reads a 5 GB log file with streams and the service runs out of memory. What went wrong?', md='''
The code collected everything into memory (`readAllLines` or `.toList()` / `sorted()` on the whole stream).

```java
try (Stream<String> lines = Files.lines(path)) {          // lazy, line by line; closes the file
    Map<String, Long> errorsByCode = lines
        .filter(l -> l.contains("ERROR"))
        .map(l -> l.split(" ")[3])
        .collect(Collectors.groupingBy(c -> c, Collectors.counting()));   // only small aggregate kept
}
```

- Avoid `sorted()`/`distinct()` on huge streams (they buffer everything).
- Always close I/O streams (try-with-resources).
'''),
    dict(topic=T, q='Scenario: A stream inside a JPA service causes hundreds of SQL queries. Why?', md='''
`orders.stream().map(o -> o.getItems().size())` touches a **lazy** collection per element → **N+1 queries**. Streams do not change how JPA loads data.

- Fetch what you need up front: `JOIN FETCH`, `@EntityGraph`, or a DTO projection query.
- Or let the DB aggregate (`select o.id, count(i) ... group by`).
- For huge result sets use `Stream<Order> findAllBy...()` with `@QueryHints(fetchSize)` inside a read-only transaction, and close it.
'''),
]
