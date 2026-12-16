/* Step-by-step animated explainers. Each animation is a scene of boxes (nodes) and moving
   chips (tokens). Steps are cumulative: step i = all changes of steps 0..i. */
(function () {
  'use strict';
  var A = {};

  // ---------------------------------------------------------------- helpers to build defs
  function range(n) { var a = []; for (var i = 0; i < n; i++) a.push(i); return a; }
  function each(ids, props) { var o = {}; ids.forEach(function (id) { o[id] = Object.assign({}, props); }); return o; }
  function merge() { var o = {}; for (var i = 0; i < arguments.length; i++) Object.assign(o, arguments[i]); return o; }

  /* A snake-shaped flow of stages: one token walks through every stage. */
  function flow(cfg) {
    var cols = cfg.cols, w = cfg.w, gapX = (1000 - 20 - cols * w) / (cols - 1), rowH = cfg.rowH || 160, nh = cfg.nh || 80;
    var nodes = [], edges = [], steps = [];
    cfg.items.forEach(function (it, i) {
      var r = Math.floor(i / cols), c = i % cols;
      if (r % 2 === 1) c = cols - 1 - c;
      nodes.push({ id: 's' + i, x: 10 + c * (w + gapX), y: 20 + r * rowH, w: w, h: nh, label: it.label, cls: it.cls || '' });
      if (i) edges.push(['s' + (i - 1), 's' + i]);
    });
    steps.push({ t: cfg.intro, code: cfg.introCode });
    cfg.items.forEach(function (it, i) {
      var set = {};
      set['s' + i] = { cls: (it.cls || '') + ' on' };
      if (i) set['s' + (i - 1)] = { cls: (cfg.items[i - 1].cls || '') + ' done' };
      var tok = {}; tok[cfg.token || 'bean'] = { at: 's' + i, label: it.tok || cfg.tokLabel || 'bean' };
      steps.push({ t: '<b>' + (i + 1) + '. ' + it.label.replace(/\n/g, ' ') + '</b> — ' + it.t, code: it.code, set: set, tok: tok });
    });
    if (cfg.outro) steps.push({ t: cfg.outro, code: cfg.outroCode, set: each(['s' + (cfg.items.length - 1)], { cls: 'done' }) });
    return { title: cfg.title, h: 20 + Math.ceil(cfg.items.length / cols) * rowH - (rowH - nh) + 20, nodes: nodes, edges: edges, steps: steps };
  }

  // ---------------------------------------------------------------- HashMap
  (function () {
    var B = range(8).map(function (i) { return 'b' + i; });
    var N = range(16).map(function (i) { return 'n' + i; });
    var nodes = [
      { id: 'in', x: 300, y: 8, w: 400, h: 52, label: 'HashMap<String,Integer> map', cls: 'input' },
      { id: 'tg', x: 10, y: 92, w: 980, h: 214, label: 'table[]  capacity 8 · threshold 8 × 0.75 = 6', kind: 'grp' },
      { id: 'ng', x: 10, y: 320, w: 980, h: 150, label: 'new table[]  capacity 16 · threshold 12', kind: 'grp', hide: true }
    ];
    B.forEach(function (id, i) { nodes.push({ id: id, x: 25 + i * 121, y: 128, w: 105, h: 44, label: '[' + i + ']' }); });
    N.forEach(function (id, i) { nodes.push({ id: id, x: 18 + i * 61, y: 352, w: 55, h: 34, label: String(i), hide: true }); });
    var NEW = { x: 500, y: 76 };
    A.hashmap = {
      title: 'How HashMap works internally (put, collision, get, resize)', h: 480, nodes: nodes, edges: [],
      steps: [
        { t: 'A HashMap keeps an array of <b>buckets</b>. Each bucket holds a linked list (or a red-black tree) of <code>Node{hash, key, value, next}</code>. Real default capacity is 16; we use 8 to keep it small.', code: 'transient Node<K,V>[] table;   // created lazily on the first put()' },
        { t: '<b>put("apple", 1)</b>: take <code>hashCode()</code>, mix in the high bits, then <code>index = hash & (n - 1)</code>. "apple" → bucket 2.', code: 'hash = h ^ (h >>> 16);   index = hash & (8 - 1)   // = 2', set: { in: { label: 'put("apple", 1)' } }, tok: { apple: { label: 'apple=1', xy: [NEW.x, NEW.y] } } },
        { t: 'Bucket 2 is empty, so a new Node is stored there. size = 1.', hl: ['b2'], tok: { apple: { at: 'b2', dy: 56 } } },
        { t: '<b>put("banana", 2)</b> → index 5 → empty bucket → stored. size = 2.', set: { in: { label: 'put("banana", 2)' } }, tok: { banana: { label: 'banana=2', at: 'b5', dy: 56 } }, hl: ['b5'] },
        { t: '<b>put("cherry", 3)</b> also hashes to index 2: a <b>collision</b>.', code: 'index("cherry") = 2   // same bucket as "apple"', set: { in: { label: 'put("cherry", 3)' } }, tok: { cherry: { label: 'cherry=3', xy: [NEW.x, NEW.y] } } },
        { t: 'HashMap walks the chain: same hash? then <code>equals()</code>. "apple".equals("cherry") is false, so the new node is <b>appended to the tail</b>. In Java 8+, a chain longer than 8 (with capacity ≥ 64) becomes a <b>red-black tree</b> → O(log n) instead of O(n).', code: 'if (p.hash == hash && (p.key == key || key.equals(p.key))) replace;  else p.next = newNode(...);', hl: ['b2', 'apple'], tok: { cherry: { at: 'b2', dy: 98 } } },
        { t: '<b>put("apple", 9)</b>: equals() matches the existing key, so only the <b>value is replaced</b> and the old value 1 is returned. Size stays 3.', code: 'V old = e.value;  e.value = 9;  return old;   // 1', set: { in: { label: 'put("apple", 9)' } }, tok: { apple: { label: 'apple=9', cls: 'upd' } }, hl: ['b2'] },
        { t: '<b>get("cherry")</b>: same index calculation → bucket 2 → compare with apple (no) → cherry (yes) → return 3. Average O(1).', code: 'map.get("cherry")   // 3', set: { in: { label: 'get("cherry")' } }, tok: { apple: { cls: '' } }, hl: ['b2', 'apple', 'cherry'] },
        { t: 'More puts fill other buckets. size = 6, exactly the threshold.', set: { in: { label: 'put dog, egg, fig' } }, tok: { dog: { label: 'dog=4', at: 'b7', dy: 56 }, egg: { label: 'egg=5', at: 'b0', dy: 56 }, fig: { label: 'fig=6', at: 'b3', dy: 56 } } },
        { t: '<b>put("grape", 7)</b> makes size 7 &gt; threshold 6, so the table must grow.', set: { in: { label: 'put("grape", 7)' }, tg: { label: 'table[]  size 7 > threshold 6 → resize!', cls: 'warn' } }, tok: { grape: { label: 'grape=7', at: 'b6', dy: 56 } } },
        {
          t: '<b>Resize</b>: capacity doubles to 16. Each node either stays at index <code>i</code> or moves to <code>i + 8</code>; one extra hash bit <code>(hash & oldCap)</code> decides, so keys are not re-hashed from scratch.',
          code: 'newCap = oldCap << 1;   newIndex = (hash & oldCap) == 0 ? i : i + oldCap;',
          set: merge(each(B, { cls: 'dim' }), each(N, { hide: false }), { ng: { hide: false }, tg: { cls: 'dim' } }),
          tok: { apple: { at: 'n2', dy: 46 }, cherry: { at: 'n10', dy: 46 }, banana: { at: 'n13', dy: 46 }, dog: { at: 'n7', dy: 46 }, egg: { at: 'n8', dy: 46 }, fig: { at: 'n3', dy: 46 }, grape: { at: 'n6', dy: 46 } }
        },
        { t: '<b>Remember:</b> keys must override <code>equals()</code> and <code>hashCode()</code> consistently and should be immutable; one <code>null</code> key is allowed (bucket 0); HashMap is not thread-safe → use ConcurrentHashMap.' }
      ]
    };
  })();

  // ---------------------------------------------------------------- HashSet
  (function () {
    var B = range(6).map(function (i) { return 'b' + i; });
    var nodes = [
      { id: 'in', x: 300, y: 8, w: 400, h: 50, label: 'HashSet<String> set', cls: 'input' },
      { id: 'mg', x: 10, y: 92, w: 980, h: 290, label: 'backing HashMap<E, Object>  (value is always PRESENT)', kind: 'grp' }
    ];
    B.forEach(function (id, i) { nodes.push({ id: id, x: 30 + i * 160, y: 130, w: 140, h: 44, label: '[' + i + ']' }); });
    A.hashset = {
      title: 'How HashSet works internally', h: 392, nodes: nodes, edges: [],
      steps: [
        { t: 'A HashSet is a thin wrapper around a <b>HashMap</b>: each element is stored as a <b>key</b>, and the value is one shared dummy object <code>PRESENT</code>.', code: 'private transient HashMap<E,Object> map;   private static final Object PRESENT = new Object();' },
        { t: '<b>add("apple")</b> simply calls <code>map.put("apple", PRESENT)</code>.', code: 'public boolean add(E e) { return map.put(e, PRESENT) == null; }', set: { in: { label: 'add("apple")' } }, tok: { apple: { label: 'apple → PRESENT', xy: [500, 76] } } },
        { t: '"apple".hashCode() selects bucket 1. It is empty, so the key is stored; put() returned <code>null</code>, so add() returns <b>true</b>.', hl: ['b1'], tok: { apple: { at: 'b1', dy: 60 } } },
        { t: '<b>add("mango")</b> → bucket 4 → stored → true.', set: { in: { label: 'add("mango")' } }, tok: { mango: { label: 'mango → PRESENT', at: 'b4', dy: 60 } }, hl: ['b4'] },
        { t: '<b>add("apple")</b> again…', set: { in: { label: 'add("apple")   // duplicate' } }, tok: { dup: { label: 'apple', xy: [500, 76], cls: 'bad' } } },
        { t: 'Same hashCode → bucket 1 → <code>equals()</code> is true → the map only overwrites the value. put() returns PRESENT (not null), so add() returns <b>false</b> and no duplicate is stored.', hl: ['apple', 'b1'], tok: { dup: { at: 'b1', dy: 104 } } },
        { t: '<b>contains("mango")</b> = <code>map.containsKey()</code>: one hash + one equals check → O(1) on average.', code: 'set.contains("mango")   // true', set: { in: { label: 'contains("mango")' } }, tok: { dup: { hide: true } }, hl: ['b4', 'mango'] },
        { t: 'No ordering guarantee. Need insertion order → <b>LinkedHashSet</b>; sorted order → <b>TreeSet</b> (red-black tree, O(log n), uses compareTo). Custom objects must implement <code>equals()</code> and <code>hashCode()</code> together.' }
      ]
    };
  })();

  // ---------------------------------------------------------------- ConcurrentHashMap
  (function () {
    var B = range(8).map(function (i) { return 'b' + i; });
    var nodes = [
      { id: 'T1', x: 40, y: 8, w: 220, h: 52, label: 'Thread T1', cls: 'thread' },
      { id: 'T2', x: 390, y: 8, w: 220, h: 52, label: 'Thread T2', cls: 'thread' },
      { id: 'T3', x: 740, y: 8, w: 220, h: 52, label: 'Thread T3 (reader)', cls: 'thread' },
      { id: 'tg', x: 10, y: 110, w: 980, h: 260, label: 'volatile Node[] table', kind: 'grp' },
      { id: 'cnt', x: 10, y: 392, w: 470, h: 56, label: 'size = baseCount + CounterCell[]' },
      { id: 'nt', x: 520, y: 392, w: 470, h: 56, label: 'nextTable[16] (resize in progress)', hide: true }
    ];
    B.forEach(function (id, i) { nodes.push({ id: id, x: 25 + i * 121, y: 144, w: 105, h: 44, label: '[' + i + ']' }); });
    A.concurrenthashmap = {
      title: 'How ConcurrentHashMap works (CAS, bin locks, lock-free reads, resize)', h: 460, nodes: nodes, edges: [],
      steps: [
        { t: 'Java 8+ ConcurrentHashMap has <b>no segments</b>: one array of bins. <b>Reads never lock</b>; a write locks at most <b>one bin</b>.' },
        { t: 'T1 puts k1. Bin 1 is empty, so it inserts with a single <b>CAS</b> (compare-and-swap) — no lock at all.', code: 'if (tabAt(tab, i) == null && casTabAt(tab, i, null, new Node<>(hash, key, value))) break;', set: { T1: { label: 'T1: put(k1)' } }, tok: { k1: { label: 'k1', at: 'b1', dy: 56 } }, hl: ['T1', 'b1'] },
        { t: 'At the same moment T2 CASes k2 into bin 5. Different bins → both writes run in <b>parallel</b>.', set: { T2: { label: 'T2: put(k2)' } }, tok: { k2: { label: 'k2', at: 'b5', dy: 56 } }, hl: ['T2', 'b5'] },
        { t: 'Now both target bin 1, which is not empty. T1 takes <code>synchronized</code> on the bin\'s <b>first node</b> and appends k3. T2 waits — but only for this bin.', code: 'synchronized (f) {  /* f = first node of bin 1: append to list or tree */ }', set: { T1: { label: 'T1: put(k3)' }, T2: { label: 'T2: put(k4)' }, b1: { label: '[1] 🔒 T1', cls: 'locked' } }, tok: { k3: { label: 'k3', at: 'b1', dy: 98 }, k4: { label: 'k4 waiting', at: 'T2', dy: 52, cls: 'wait' } } },
        { t: 'T1 releases the lock; T2 locks bin 1 and appends k4. Contention is limited to <b>one bin</b>, not the whole map (Hashtable locks everything).', set: { b1: { label: '[1]', cls: '' } }, tok: { k4: { label: 'k4', at: 'b1', dy: 140, cls: '' } }, hl: ['b1'] },
        { t: 'T3 reads k3 with <b>no lock</b>: the table and node fields are <code>volatile</code>, so it sees the latest completed write.', code: 'map.get(k3)   // lock-free read', set: { T3: { label: 'T3: get(k3)' } }, hl: ['T3', 'k3'] },
        { t: '<code>size()</code> adds <code>baseCount</code> and striped <b>CounterCells</b> (like LongAdder) so threads do not fight over one counter. Under concurrent updates the result is an estimate.', code: 'long n = map.mappingCount();', hl: ['cnt'] },
        { t: '<b>Resize</b>: bins are moved to a table twice as large. A moved bin is replaced by a <b>ForwardingNode</b> (hash = MOVED); any thread that hits one <b>helps transfer</b>, then retries on the new table.', set: merge(each(B, { label: 'MOVED', cls: 'fwd' }), { nt: { hide: false, cls: 'on' } }) },
        { t: 'Rules: <b>no null keys or values</b> (a null from get() must mean "absent"). Use the atomic methods <code>compute</code>, <code>merge</code>, <code>putIfAbsent</code> instead of get-then-put.', code: 'counts.merge(word, 1, Integer::sum);   // atomic increment' }
      ]
    };
  })();

  // ---------------------------------------------------------------- Spring bean life cycle
  A.beanlifecycle = flow({
    title: 'Spring bean life cycle (correct order)', cols: 4, w: 225, nh: 86, rowH: 150, token: 'bean', tokLabel: 'orderService',
    intro: 'The container creates, wires, initializes, uses and finally destroys every singleton bean. Watch the bean move through each callback in order.',
    introCode: '@Service public class OrderService implements BeanNameAware, InitializingBean, DisposableBean { ... }',
    items: [
      { label: 'Instantiate\n(constructor)', t: 'The container calls the constructor (constructor injection happens here).', code: 'new OrderService(paymentClient)' },
      { label: 'Populate properties\n(@Autowired, setters)', t: 'Field and setter dependencies are injected.', code: '@Autowired void setRepo(OrderRepository repo)' },
      { label: 'Aware callbacks', t: 'BeanNameAware, BeanFactoryAware, ApplicationContextAware give the bean its name and container references.', code: 'setBeanName("orderService"); setApplicationContext(ctx);' },
      { label: 'BeanPostProcessor\nbefore init', t: 'postProcessBeforeInitialization() of every BeanPostProcessor runs. @PostConstruct is actually invoked here by CommonAnnotationBeanPostProcessor.', code: 'Object postProcessBeforeInitialization(Object bean, String name)' },
      { label: '@PostConstruct', t: 'Your annotated init method runs: all dependencies are ready.', code: '@PostConstruct void warmUpCache() { ... }' },
      { label: 'afterPropertiesSet()', t: 'InitializingBean callback (Spring-specific interface; prefer @PostConstruct).', code: 'public void afterPropertiesSet() { ... }' },
      { label: 'Custom init-method', t: 'Declared with @Bean(initMethod = "init") or XML init-method.', code: '@Bean(initMethod = "init", destroyMethod = "close")' },
      { label: 'BeanPostProcessor\nafter init', t: 'postProcessAfterInitialization(): this is where <b>AOP proxies</b> are created (@Transactional, @Async, @Cacheable). The container may now hold a proxy instead of the raw object.', code: 'return proxyFactory.getProxy();' },
      { label: 'Bean ready\n(in use)', t: 'The bean (or its proxy) is injected into others and serves requests. Singleton: one per container.', cls: 'ok' },
      { label: '@PreDestroy', t: 'On context close (shutdown, SIGTERM), annotated destroy methods run first. Not called for prototype beans.', code: '@PreDestroy void flush() { ... }' },
      { label: 'DisposableBean\ndestroy()', t: 'Then the DisposableBean interface callback.', code: 'public void destroy() { ... }' },
      { label: 'Custom\ndestroy-method', t: 'Finally the configured destroy method (e.g. close() on a DataSource is inferred automatically).', code: '@Bean(destroyMethod = "close")' }
    ],
    outro: 'Order to remember: <b>Constructor → DI → Aware → BPP-before → @PostConstruct → afterPropertiesSet → init-method → BPP-after (proxy) → ready → @PreDestroy → destroy() → destroy-method</b>.'
  });

  // ---------------------------------------------------------------- Spring Boot startup life cycle
  A.springboot = flow({
    title: 'Spring Boot application startup life cycle', cols: 5, w: 178, nh: 86, rowH: 150, token: 'app', tokLabel: 'app',
    intro: 'What happens between <code>main()</code> and "Started Application in 2.1 seconds"?',
    introCode: 'public static void main(String[] args) { SpringApplication.run(App.class, args); }',
    items: [
      { label: 'main()', t: 'JVM starts the app; @SpringBootApplication = @Configuration + @EnableAutoConfiguration + @ComponentScan.' },
      { label: 'SpringApplication\n.run()', t: 'Decides the app type (servlet, reactive, none), loads ApplicationContextInitializers and listeners from spring.factories / AutoConfiguration.imports.', tok: 'starting' },
      { label: 'Prepare\nEnvironment', t: 'Reads application.properties/yml, profile files, env variables, command-line args into the Environment; active profiles are decided.', code: 'spring.profiles.active=prod' },
      { label: 'Print banner', t: 'The banner is printed (spring.main.banner-mode=off disables it).' },
      { label: 'Create\nApplicationContext', t: 'AnnotationConfigServletWebServerApplicationContext for a web app.' },
      { label: 'Load bean\ndefinitions', t: 'Component scan finds @Component/@Service/@Repository/@Controller; auto-configuration classes are added and filtered by <b>@Conditional</b> (OnClass, OnMissingBean, OnProperty).', code: '@ConditionalOnMissingBean(DataSource.class)' },
      { label: 'BeanFactory\nPostProcessors', t: 'Modify bean definitions before any bean exists: @Configuration class parsing, property placeholders.' },
      { label: 'Register\nBeanPostProcessors', t: 'BPPs (autowiring, @PostConstruct, AOP proxy creators) are created first so they can process every other bean.' },
      { label: 'Instantiate\nsingletons', t: 'All non-lazy singletons go through the full bean life cycle (constructor → DI → init → proxies).', tok: 'beans' },
      { label: 'Start embedded\nweb server', t: 'Embedded Tomcat/Jetty/Undertow starts on server.port (8080) and DispatcherServlet is registered.', code: 'Tomcat started on port 8080 (http)' },
      { label: 'ApplicationStarted\nEvent', t: 'Context is refreshed and started; listeners can react.' },
      { label: 'Runners', t: 'CommandLineRunner / ApplicationRunner beans run (ordered with @Order) — good for one-time startup tasks.', code: '@Bean CommandLineRunner seed(Repo r) { return args -> r.save(...); }' },
      { label: 'ApplicationReady\nEvent', t: 'App is ready: readiness probe (actuator /health/readiness) reports UP and traffic can be sent.', cls: 'ok', tok: 'ready' },
      { label: 'Serving\nrequests', t: 'Requests flow through filters → DispatcherServlet → controllers.', cls: 'ok' },
      { label: 'Graceful\nshutdown', t: 'On SIGTERM: stop accepting requests, finish in-flight ones (server.shutdown=graceful), close the context → @PreDestroy and destroy methods run.', code: 'server.shutdown=graceful\nspring.lifecycle.timeout-per-shutdown-phase=30s', tok: 'stopping' }
    ],
    outro: 'In short: <b>run() → Environment → Context → bean definitions (+ auto-config) → post-processors → singletons → web server → runners → ready → shutdown</b>.'
  });

  // ---------------------------------------------------------------- Spring MVC request flow
  A.springmvc = {
    title: 'Spring MVC request life cycle (DispatcherServlet flow)', h: 400,
    nodes: [
      { id: 'client', x: 10, y: 170, w: 130, h: 64, label: 'Client' },
      { id: 'filt', x: 165, y: 170, w: 160, h: 64, label: 'Filter chain\n(Security, CORS)' },
      { id: 'ds', x: 350, y: 170, w: 180, h: 64, label: 'DispatcherServlet', cls: 'input' },
      { id: 'hm', x: 350, y: 30, w: 180, h: 64, label: 'HandlerMapping' },
      { id: 'inter', x: 560, y: 30, w: 180, h: 64, label: 'Interceptor\npreHandle()' },
      { id: 'ha', x: 560, y: 170, w: 180, h: 64, label: 'HandlerAdapter\n(arg resolvers)' },
      { id: 'ctl', x: 770, y: 170, w: 220, h: 64, label: '@RestController\nOrderController' },
      { id: 'svc', x: 770, y: 310, w: 220, h: 64, label: '@Service → @Repository' },
      { id: 'conv', x: 350, y: 310, w: 180, h: 64, label: 'HttpMessageConverter\n(Jackson → JSON)' },
      { id: 'adv', x: 560, y: 310, w: 180, h: 64, label: '@ControllerAdvice\n@ExceptionHandler' }
    ],
    edges: [['client', 'filt'], ['filt', 'ds'], ['ds', 'hm'], ['hm', 'inter'], ['ds', 'ha'], ['ha', 'ctl'], ['ctl', 'svc'], ['ds', 'conv'], ['ctl', 'adv']],
    steps: [
      { t: 'Every request in Spring MVC goes through one front controller, the <b>DispatcherServlet</b>.' },
      { t: 'A client sends <code>GET /orders/42</code>. Embedded Tomcat accepts it on a worker thread.', tok: { req: { label: 'GET /orders/42', at: 'client', dy: -50 } } },
      { t: '<b>Servlet filters</b> run first: Spring Security authenticates the JWT/session, CORS, logging. A filter may stop the request with 401/403 before MVC is reached.', tok: { req: { at: 'filt', dy: -50 } }, hl: ['filt'] },
      { t: 'The request reaches the <b>DispatcherServlet</b>.', tok: { req: { at: 'ds', dy: -50 } }, hl: ['ds'] },
      { t: '<b>HandlerMapping</b> finds the method mapped to GET /orders/{id}.', code: '@GetMapping("/orders/{id}")', tok: { req: { at: 'hm', dy: 50 } }, hl: ['hm'] },
      { t: '<b>HandlerInterceptor.preHandle()</b> runs (tenant check, timing, logging).', tok: { req: { at: 'inter', dy: 50 } }, hl: ['inter'] },
      { t: '<b>HandlerAdapter</b> resolves arguments: <code>@PathVariable id = 42</code>, <code>@RequestBody</code> via message converters, <code>@Valid</code> validation.', tok: { req: { at: 'ha', dy: -50 } }, hl: ['ha'] },
      { t: 'The <b>controller method</b> runs.', code: 'public OrderDto get(@PathVariable long id) { return service.find(id); }', tok: { req: { at: 'ctl', dy: -50 } }, hl: ['ctl'] },
      { t: 'The <b>service</b> applies business rules inside <code>@Transactional</code>; the repository queries the database.', tok: { req: { at: 'svc', dy: -50, label: 'findById(42)' } }, hl: ['svc'] },
      { t: 'The DTO returns to the controller.', tok: { req: { at: 'ctl', dy: -50, label: 'OrderDto' } } },
      { t: 'Because of <code>@RestController</code> (= @ResponseBody), the return value is written by an <b>HttpMessageConverter</b> (Jackson) as JSON. No view resolver is involved.', tok: { req: { at: 'conv', dy: 50, label: '{"id":42,...}' } }, hl: ['conv'] },
      { t: 'Response <b>200 OK</b> goes back through the filters to the client; interceptor postHandle/afterCompletion run.', tok: { req: { at: 'client', dy: -50, label: '200 OK + JSON', cls: 'ok' } } },
      { t: 'If the controller throws, <b>@ControllerAdvice</b> maps the exception to a clean error response, e.g. 404 with a ProblemDetail body.', code: '@ExceptionHandler(OrderNotFoundException.class)\nResponseEntity<ProblemDetail> notFound(OrderNotFoundException e) { ... }', tok: { err: { label: 'OrderNotFound → 404', at: 'adv', dy: -40, cls: 'bad' } }, hl: ['adv'] }
    ]
  };

  // ---------------------------------------------------------------- Kafka architecture
  A.kafka = {
    title: 'Kafka architecture: producers, partitions, replication, consumer groups', h: 560,
    nodes: [
      { id: 'pg', x: 10, y: 10, w: 200, h: 540, label: 'Producers', kind: 'grp' },
      { id: 'pA', x: 25, y: 120, w: 170, h: 60, label: 'order-service' },
      { id: 'pB', x: 25, y: 340, w: 170, h: 60, label: 'payment-service' },
      { id: 'cl', x: 228, y: 10, w: 484, h: 540, label: 'Kafka cluster · topic "orders" · 3 partitions · RF = 2', kind: 'grp' },
      { id: 'br1', x: 243, y: 48, w: 454, h: 152, label: 'Broker 1', kind: 'grp' },
      { id: 'br2', x: 243, y: 214, w: 454, h: 152, label: 'Broker 2', kind: 'grp' },
      { id: 'br3', x: 243, y: 380, w: 454, h: 152, label: 'Broker 3', kind: 'grp' },
      { id: 'p0L', x: 258, y: 96, w: 205, h: 84, label: 'P0 ★ leader', cls: 'lead' },
      { id: 'p2F', x: 478, y: 96, w: 205, h: 84, label: 'P2 follower' },
      { id: 'p1L', x: 258, y: 262, w: 205, h: 84, label: 'P1 ★ leader', cls: 'lead' },
      { id: 'p0F', x: 478, y: 262, w: 205, h: 84, label: 'P0 follower' },
      { id: 'p2L', x: 258, y: 428, w: 205, h: 84, label: 'P2 ★ leader', cls: 'lead' },
      { id: 'p1F', x: 478, y: 428, w: 205, h: 84, label: 'P1 follower' },
      { id: 'cg', x: 730, y: 10, w: 260, h: 300, label: 'Consumer group "billing"', kind: 'grp' },
      { id: 'c1', x: 745, y: 60, w: 230, h: 70, label: 'consumer C1' },
      { id: 'c2', x: 745, y: 190, w: 230, h: 70, label: 'consumer C2' },
      { id: 'cg2', x: 730, y: 330, w: 260, h: 220, label: 'Consumer group "analytics"', kind: 'grp' },
      { id: 'c3', x: 745, y: 400, w: 230, h: 70, label: 'consumer C3' }
    ],
    edges: [],
    steps: [
      { t: 'Producers write records to a <b>topic</b>. The topic is split into <b>partitions</b> spread across <b>brokers</b>; each partition has one <b>leader</b> and follower replicas. Consumers in a <b>group</b> share the partitions.' },
      { t: 'order-service sends a record with key <code>order-42</code>.', code: 'producer.send(new ProducerRecord<>("orders", "order-42", json));', tok: { m1: { label: 'key=order-42', at: 'pA', dy: 50 } }, hl: ['pA'] },
      { t: 'The partitioner computes <code>murmur2(key) % 3 = 1</code>, so the record is appended to the <b>leader of P1</b> on Broker 2 at offset 0.', tok: { m1: { at: 'p1L', dy: 14 } }, hl: ['p1L'] },
      { t: 'The follower on Broker 3 fetches it. With <code>acks=all</code>, the producer is acknowledged only when all <b>in-sync replicas (ISR)</b> have the record.', code: 'acks=all   enable.idempotence=true   min.insync.replicas=2', tok: { m1r: { label: 'order-42 (copy)', at: 'p1F', dy: 14 } }, hl: ['p1F'] },
      { t: 'payment-service sends key <code>order-7</code> → hash → <b>P0</b> on Broker 1.', tok: { m2: { label: 'key=order-7', at: 'p0L', dy: 14 } }, hl: ['pB', 'p0L'] },
      { t: 'Another event for <code>order-42</code> goes to the <b>same partition</b>, so events of one order stay in sequence. Ordering is guaranteed per partition, not per topic.', tok: { m3: { label: 'order-42 #2', at: 'p1L', dy: 38 } }, hl: ['p1L'] },
      { t: 'Group "billing" splits partitions: each partition is read by <b>exactly one</b> consumer of the group. Consumers beyond the partition count sit idle.', set: { c1: { label: 'C1 ← P0, P1' }, c2: { label: 'C2 ← P2' } }, hl: ['c1', 'c2'] },
      { t: 'C1 polls P1, processes order-42, then <b>commits offset</b> 1. After a crash it resumes from the last committed offset → <b>at-least-once</b> delivery, so handlers must be idempotent.', code: 'records = consumer.poll(Duration.ofMillis(500));  process(records);  consumer.commitSync();', set: { c1: { label: 'C1 ← P0, P1 · committed P1=1' } }, tok: { m1c: { label: 'order-42', at: 'c1', dy: 52, cls: 'ok' } } },
      { t: 'Group "analytics" keeps <b>its own offsets</b> and also reads every record: pub/sub between groups, queue semantics within a group.', set: { c3: { label: 'C3 ← P0, P1, P2' } }, tok: { m1d: { label: 'order-42', at: 'c3', dy: 52, cls: 'ok' } } },
      { t: '<b>Broker 2 fails.</b> The controller (KRaft) elects the in-sync follower of P1 on Broker 3 as the new leader. Clients refresh metadata and continue; nothing is lost thanks to RF=2 + acks=all.', set: { br2: { label: 'Broker 2 ✖ down', cls: 'down' }, p1L: { cls: 'down' }, p0F: { cls: 'down' }, p1F: { label: 'P1 ★ new leader', cls: 'lead ok' } } },
      { t: 'Consumer C2 crashes → heartbeats stop → <b>rebalance</b>: P2 is reassigned to C1, which continues from P2\'s last committed offset.', set: { c2: { label: 'C2 ✖ left group', cls: 'down' }, c1: { label: 'C1 ← P0, P1, P2' } }, hl: ['c1'] }
    ]
  };

  // ---------------------------------------------------------------- JVM architecture
  A.jvm = {
    title: 'Java (JVM) architecture: compile, load, memory, execute', h: 640,
    nodes: [
      { id: 'src', x: 20, y: 14, w: 180, h: 56, label: 'Hello.java' },
      { id: 'javac', x: 250, y: 14, w: 160, h: 56, label: 'javac' },
      { id: 'cls', x: 460, y: 14, w: 220, h: 56, label: 'Hello.class (bytecode)' },
      { id: 'clg', x: 10, y: 96, w: 980, h: 128, label: 'Class Loader Subsystem', kind: 'grp' },
      { id: 'boot', x: 28, y: 136, w: 180, h: 62, label: 'Bootstrap\n(java.base)' },
      { id: 'plat', x: 228, y: 136, w: 180, h: 62, label: 'Platform' },
      { id: 'app', x: 428, y: 136, w: 180, h: 62, label: 'Application\n(classpath)' },
      { id: 'ld', x: 640, y: 136, w: 100, h: 62, label: 'Load' },
      { id: 'lk', x: 755, y: 136, w: 100, h: 62, label: 'Link' },
      { id: 'ini', x: 870, y: 136, w: 105, h: 62, label: 'Initialize' },
      { id: 'rda', x: 10, y: 244, w: 980, h: 232, label: 'Runtime Data Areas', kind: 'grp' },
      { id: 'meta', x: 28, y: 284, w: 200, h: 172, label: 'Method Area\n(Metaspace)\nclass metadata,\nstatics' },
      { id: 'heap', x: 246, y: 284, w: 366, h: 172, label: 'Heap (shared by all threads)', kind: 'grp' },
      { id: 'eden', x: 262, y: 340, w: 110, h: 90, label: 'Eden' },
      { id: 's0', x: 382, y: 340, w: 55, h: 90, label: 'S0' },
      { id: 's1', x: 445, y: 340, w: 55, h: 90, label: 'S1' },
      { id: 'old', x: 510, y: 340, w: 90, h: 90, label: 'Old' },
      { id: 'stack', x: 630, y: 284, w: 140, h: 172, label: 'Java Stacks\n(one per thread)' },
      { id: 'pc', x: 788, y: 284, w: 185, h: 80, label: 'PC Registers' },
      { id: 'nst', x: 788, y: 376, w: 185, h: 80, label: 'Native Method\nStack' },
      { id: 'ee', x: 10, y: 496, w: 640, h: 134, label: 'Execution Engine', kind: 'grp' },
      { id: 'interp', x: 28, y: 536, w: 185, h: 72, label: 'Interpreter' },
      { id: 'jit', x: 230, y: 536, w: 195, h: 72, label: 'JIT compiler\n(C1 / C2)' },
      { id: 'gc', x: 442, y: 536, w: 190, h: 72, label: 'Garbage\nCollector' },
      { id: 'jni', x: 670, y: 536, w: 140, h: 72, label: 'JNI' },
      { id: 'nlib', x: 830, y: 536, w: 150, h: 72, label: 'Native\nlibraries' }
    ],
    edges: [['src', 'javac'], ['javac', 'cls'], ['ld', 'lk'], ['lk', 'ini'], ['interp', 'jit'], ['jni', 'nlib']],
    steps: [
      { t: '"Write once, run anywhere": <b>javac</b> turns source into platform-neutral <b>bytecode</b>; the <b>JVM</b> loads, verifies and executes it on any OS.' },
      { t: 'javac compiles <code>Hello.java</code> into <code>Hello.class</code>.', code: 'javac Hello.java', tok: { c: { label: 'Hello', at: 'src', dy: 0 } }, hl: ['src', 'javac'] },
      { t: 'The output is bytecode — not machine code.', tok: { c: { at: 'cls', dy: 0, label: 'Hello.class' } }, hl: ['cls'] },
      { t: '<code>java Hello</code>: the <b>Application</b> class loader is asked first, but it <b>delegates to its parent</b> before searching itself.', code: 'ClassLoader.getSystemClassLoader().loadClass("Hello")', tok: { c: { at: 'app', dy: 0 } }, hl: ['app'] },
      { t: '…the Platform loader delegates again…', tok: { c: { at: 'plat', dy: 0 } }, hl: ['plat'] },
      { t: '…to <b>Bootstrap</b> (native code), which loads core <code>java.*</code> classes. It does not find Hello, so the request comes back down.', tok: { c: { at: 'boot', dy: 0 } }, hl: ['boot'] },
      { t: 'The Application loader finds Hello.class on the classpath and loads it. Parent-first delegation stops user code from replacing <code>java.lang.String</code>.', tok: { c: { at: 'ld', dy: 0 } }, hl: ['app', 'ld'] },
      { t: '<b>Link</b>: verify bytecode safety → prepare static fields with default values → resolve symbolic references.', tok: { c: { at: 'lk', dy: 0 } }, hl: ['lk'] },
      { t: '<b>Initialize</b>: static initializers and static blocks run once (thread-safe).', code: 'static { CONFIG = load(); }', tok: { c: { at: 'ini', dy: 0 } }, hl: ['ini'] },
      { t: 'Class metadata, bytecode, the runtime constant pool and static variables live in the <b>Method Area</b> — Metaspace (native memory) since Java 8.', tok: { c: { at: 'meta', dy: 40 } }, hl: ['meta'] },
      { t: 'The <b>main thread</b> starts: a stack frame (local variables, operand stack) is pushed on its own Java stack; its <b>PC register</b> tracks the current instruction.', set: { stack: { label: 'Java Stacks\n▸ main() frame' } }, hl: ['stack', 'pc'] },
      { t: '<code>new Order()</code> allocates the object in the <b>heap</b>, normally in <b>Eden</b>; the reference lives in the stack frame.', code: 'Order o = new Order();', tok: { o: { label: 'Order', at: 'eden', dy: 0 } }, hl: ['eden', 'stack'] },
      { t: 'The <b>Interpreter</b> runs bytecode immediately; hot methods are compiled to native code by the <b>JIT</b> (C1, then optimized by C2).', hl: ['interp', 'jit'] },
      { t: '<b>Minor GC</b>: unreachable objects in Eden are discarded; live ones are copied to a Survivor space.', tok: { o: { at: 's0', dy: 0 } }, hl: ['gc', 'eden', 's0'] },
      { t: 'Objects that survive several collections are <b>promoted</b> to the Old generation, which is collected less often (G1 mixed / full GC).', tok: { o: { at: 'old', dy: 0 } }, hl: ['gc', 'old'] },
      { t: 'Native calls (file I/O, <code>System.currentTimeMillis()</code>) go through <b>JNI</b> to native libraries using the native method stack.', hl: ['jni', 'nlib', 'nst'] }
    ]
  };

  // ---------------------------------------------------------------- Circuit breaker
  A.circuitbreaker = {
    title: 'Circuit breaker states (Resilience4j): CLOSED → OPEN → HALF_OPEN', h: 420,
    nodes: [
      { id: 'caller', x: 10, y: 40, w: 200, h: 64, label: 'order-service' },
      { id: 'cb', x: 240, y: 10, w: 510, h: 290, label: 'CircuitBreaker "payment"', kind: 'grp' },
      { id: 'closed', x: 270, y: 60, w: 180, h: 64, label: 'CLOSED' },
      { id: 'open', x: 545, y: 60, w: 180, h: 64, label: 'OPEN' },
      { id: 'half', x: 405, y: 205, w: 180, h: 64, label: 'HALF_OPEN' },
      { id: 'dn', x: 790, y: 40, w: 200, h: 64, label: 'payment-service' },
      { id: 'fb', x: 790, y: 205, w: 200, h: 64, label: 'fallback()' },
      { id: 'win', x: 10, y: 330, w: 980, h: 64, label: 'sliding window (last 10 calls): ✓ ✓ ✓ ✓ · failure rate 0 %' }
    ],
    edges: [['closed', 'open'], ['open', 'half'], ['half', 'closed']],
    steps: [
      { t: 'A circuit breaker wraps a remote call and tracks results in a <b>sliding window</b>. It protects your service from waiting on a dependency that is down.', set: { closed: { cls: 'on ok' } } },
      { t: '<b>CLOSED</b>: calls go through normally; each result is recorded.', tok: { c: { label: 'call ✓', at: 'dn', dy: 52, cls: 'ok' } }, hl: ['caller', 'dn'] },
      { t: 'payment-service becomes slow / returns 500. After <code>minimumNumberOfCalls</code>, the failure rate is 60 % — above the 50 % threshold.', set: { dn: { label: 'payment-service (500 / slow)', cls: 'down' }, win: { label: 'sliding window: ✓ ✓ ✓ ✓ ✗ ✗ ✗ ✗ ✗ ✗ · failure rate 60 % > 50 %', cls: 'warn' } }, tok: { c: { label: 'call ✗', cls: 'bad' } } },
      { t: 'The breaker <b>trips to OPEN</b>.', set: { closed: { cls: '' }, open: { cls: 'on bad' } }, tok: { c: { hide: true } } },
      { t: '<b>OPEN</b>: calls fail fast with <code>CallNotPermittedException</code> and the <b>fallback</b> answers (cached data, "payment pending", queue for later). No threads pile up.', code: '@CircuitBreaker(name = "payment", fallbackMethod = "pending")\nPaymentResult pay(Order o) { return client.charge(o); }\nPaymentResult pending(Order o, Throwable t) { return PaymentResult.pending(o.id()); }', tok: { f: { label: 'fast fallback', at: 'fb', dy: 52, cls: 'ok' } }, hl: ['fb'] },
      { t: 'After <code>waitDurationInOpenState</code> (30 s) it moves to <b>HALF_OPEN</b> and lets a few trial calls through.', set: { open: { cls: '' }, half: { cls: 'on warn' }, win: { label: 'waited 30 s → permittedNumberOfCallsInHalfOpenState = 3', cls: '' } }, tok: { f: { hide: true } } },
      { t: 'The trial calls succeed…', set: { dn: { label: 'payment-service (recovered)', cls: 'ok' } }, tok: { t: { label: 'trial ✓ ✓ ✓', at: 'dn', dy: 52, cls: 'ok' } } },
      { t: '…so the breaker <b>closes</b> again. If the trials had failed it would go back to OPEN for another wait.', code: 'resilience4j.circuitbreaker.instances.payment:\n  slidingWindowSize: 10\n  minimumNumberOfCalls: 5\n  failureRateThreshold: 50\n  slowCallDurationThreshold: 2s\n  waitDurationInOpenState: 30s\n  permittedNumberOfCallsInHalfOpenState: 3', set: { half: { cls: '' }, closed: { cls: 'on ok' }, win: { label: 'sliding window reset · failure rate 0 %' } }, tok: { t: { hide: true } } },
      { t: 'Combine with <b>timeouts</b> (TimeLimiter), <b>retry with backoff</b> for transient errors only, and a <b>bulkhead</b> to cap concurrent calls. Never retry non-idempotent calls without an idempotency key.' }
    ]
  };

  // ---------------------------------------------------------------- engine
  function el(tag, cls, parent) { var e = document.createElement(tag); if (cls) e.className = cls; if (parent) parent.appendChild(e); return e; }

  function state(def, i) {
    var nodes = {}, toks = {};
    def.nodes.forEach(function (n) { nodes[n.id] = { label: n.label, cls: n.cls || '', hide: !!n.hide }; });
    for (var s = 0; s <= i; s++) {
      var st = def.steps[s];
      if (st.set) Object.keys(st.set).forEach(function (k) { if (nodes[k]) Object.assign(nodes[k], st.set[k]); });
      if (st.tok) Object.keys(st.tok).forEach(function (k) {
        var cur = toks[k] || { label: k, cls: '', hide: false, born: s };
        var upd = st.tok[k];
        if (upd.at) delete cur.xy;
        if (upd.xy) delete cur.at;
        toks[k] = Object.assign(cur, upd);
      });
    }
    return { nodes: nodes, toks: toks, hl: def.steps[i].hl || [] };
  }

  function mount(host, id) {
    var def = A[id];
    if (!def || host.dataset.mounted) return;
    host.dataset.mounted = '1';
    var H = def.h, byId = {};
    def.nodes.forEach(function (n) { byId[n.id] = n; });
    host.innerHTML = '';
    var wrap = el('div', 'anim-wrap', host);
    el('div', 'anim-head', wrap).innerHTML = '<span class="anim-badge">▶ Animation</span><span>' + def.title + '</span>';
    var stage = el('div', 'anim-stage', wrap);
    stage.style.aspectRatio = '1000 / ' + H;
    var svg = '<svg class="anim-edges" viewBox="0 0 1000 ' + H + '" preserveAspectRatio="none"><defs><marker id="ah-' + id + '" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="currentColor"/></marker></defs>';
    (def.edges || []).forEach(function (e) {
      var a = byId[e[0]], b = byId[e[1]];
      var p = clip(a, b), q = clip(b, a);
      svg += '<line x1="' + p[0] + '" y1="' + p[1] + '" x2="' + q[0] + '" y2="' + q[1] + '" marker-end="url(#ah-' + id + ')"/>';
    });
    stage.innerHTML = svg + '</svg>';
    var nodeEls = {};
    def.nodes.forEach(function (n) {
      var d = el('div', 'an', stage);
      d.style.left = n.x / 10 + '%'; d.style.top = n.y / H * 100 + '%';
      d.style.width = n.w / 10 + '%'; d.style.height = n.h / H * 100 + '%';
      el('span', 'an-label', d);
      nodeEls[n.id] = d;
    });
    var tokEls = {};
    var cap = el('div', 'anim-cap', wrap);
    var code = el('pre', 'anim-code', wrap);
    var ctr = el('div', 'anim-ctrl', wrap);
    ctr.innerHTML = '<button data-a="first" title="Restart">⏮</button><button data-a="prev" title="Previous step">◀</button>' +
      '<button data-a="play" class="anim-play" title="Play / pause">▶ Play</button><button data-a="next" title="Next step">▶</button>' +
      '<span class="anim-count"></span><span class="anim-bar"><i></i></span>';
    var idx = 0, timer = null;

    function pos(t) {
      if (t.xy) return t.xy;
      var n = byId[t.at];
      if (!n) return [500, H / 2];
      return [n.x + n.w / 2 + (t.dx || 0), n.y + n.h / 2 + (t.dy || 0)];
    }
    function render(i) {
      var s = state(def, i);
      def.nodes.forEach(function (n) {
        var ns = s.nodes[n.id], d = nodeEls[n.id];
        d.className = 'an ' + (n.kind || 'box') + ' ' + ns.cls + (ns.hide ? ' hidden' : '') + (s.hl.indexOf(n.id) >= 0 ? ' hl' : '');
        d.firstChild.textContent = ns.label;
      });
      Object.keys(tokEls).forEach(function (k) { if (!s.toks[k]) tokEls[k].classList.add('gone'); });
      Object.keys(s.toks).forEach(function (k) {
        var t = s.toks[k], te = tokEls[k], p = pos(t);
        if (!te) {
          te = tokEls[k] = el('div', 'atok', stage);
          te.style.left = p[0] / 10 + '%'; te.style.top = p[1] / H * 100 + '%';
          te.getBoundingClientRect();
        }
        te.className = 'atok ' + (t.cls || '') + (t.hide ? ' gone' : '') + (s.hl.indexOf(k) >= 0 ? ' hl' : '');
        te.textContent = t.label;
        te.style.left = p[0] / 10 + '%'; te.style.top = p[1] / H * 100 + '%';
      });
      var st = def.steps[i];
      cap.innerHTML = st.t || '';
      code.textContent = st.code || '';
      code.style.display = st.code ? '' : 'none';
      ctr.querySelector('.anim-count').textContent = 'Step ' + (i + 1) + ' / ' + def.steps.length;
      ctr.querySelector('.anim-bar i').style.width = (100 * (i + 1) / def.steps.length) + '%';
    }
    function go(i) { idx = Math.max(0, Math.min(def.steps.length - 1, i)); render(idx); }
    function stop() { clearInterval(timer); timer = null; ctr.querySelector('.anim-play').textContent = idx >= def.steps.length - 1 ? '↺ Replay' : '▶ Play'; }
    function play() {
      if (idx >= def.steps.length - 1) go(0);
      ctr.querySelector('.anim-play').textContent = '⏸ Pause';
      timer = setInterval(function () {
        if (idx >= def.steps.length - 1) return stop();
        go(idx + 1);
        if (idx >= def.steps.length - 1) stop();
      }, def.speed || 2600);
    }
    ctr.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      e.stopPropagation();
      var a = b.dataset.a;
      if (a === 'play') { if (timer) stop(); else play(); return; }
      stop();
      if (a === 'first') go(0); else if (a === 'prev') go(idx - 1); else if (a === 'next') go(idx + 1);
      stop();
    });
    go(0);
  }

  // line endpoint on the border of box a, pointing toward b
  function clip(a, b) {
    var ax = a.x + a.w / 2, ay = a.y + a.h / 2, bx = b.x + b.w / 2, by = b.y + b.h / 2;
    var dx = bx - ax, dy = by - ay;
    if (!dx && !dy) return [ax, ay];
    var sx = dx ? (a.w / 2) / Math.abs(dx) : Infinity, sy = dy ? (a.h / 2) / Math.abs(dy) : Infinity;
    var s = Math.min(sx, sy);
    return [ax + dx * s, ay + dy * s];
  }

  var LIST = [
    ['hashmap', 'Collections'], ['concurrenthashmap', 'Multithreading & Concurrency'], ['hashset', 'Collections'],
    ['jvm', 'JVM'], ['beanlifecycle', 'Spring'], ['springboot', 'Spring'], ['springmvc', 'Spring'],
    ['kafka', 'Kafka & Messaging'], ['circuitbreaker', 'Microservices']
  ];
  window.NotesAnim = {
    mount: mount,
    list: LIST.map(function (x) { return { id: x[0], area: x[1], title: A[x[0]].title, steps: A[x[0]].steps.length }; }),
    mountAll: function (root) { (root || document).querySelectorAll('.anim[data-anim]').forEach(function (h) { mount(h, h.dataset.anim); }); }
  };
})();
