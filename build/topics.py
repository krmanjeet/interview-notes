"""Topic list and keyword classifier."""
import re

TOPICS = [
    {'slug': 'behavioral', 'name': 'HR, Project & Leadership', 'icon': '🗣️', 'desc': 'Project explanation, production issues, leadership and behavioral questions.',
     'kw': r'\b(current project|recent project|your project|tell me about|roles? and responsibilit|technical lead|production issue|team|manager|appraisal|salary|notice period|strength|weakness|conflict|mentor|star stor|difficult|why should we|career|stakeholder)\b'},
    {'slug': 'core-java', 'name': 'Core Java & OOP', 'icon': '☕', 'desc': 'Language basics, OOP, strings, equals/hashCode, exceptions, immutability, serialization.',
     'kw': r'\b(oops?|object[- ]oriented|inheritance\w*|polymorphism\w*|encapsulation|abstraction\w*|abstract class|interface|overload\w*|overrid\w*|string|stringbuilder|stringbuffer|immutable|immutability|equals|hashcode|==|final|finally|finalize|static|constructor|exception\w*|checked|unchecked|throw|throws|try|serializ\w*|transient|clone|wrapper|autobox\w*|marker interface|access modifier|super|this keyword|object class|pass by value|enum|generics?|instanceof|main method|jdk|jre|reflection|annotation processing|inner class|nested class|anonymous class|record class|singleton class)\b'},
    {'slug': 'collections', 'name': 'Collections', 'icon': '🗂️', 'desc': 'List, Set, Map, HashMap internals, iterators, concurrent collections.',
     'kw': r'\b(collections?|hashmap|hash map|hashset|treemap|treeset|linkedhashmap|linkedlist|arraylist|vector|hashtable|concurrenthashmap|iterator|fail[- ]fast|fail[- ]safe|comparable|comparator|list|set|map|queue|deque|priorityqueue|weakhashmap|identityhashmap|bucket|load factor|rehash|copyonwrite|navigablemap|sortedmap|putifabsent|computeifabsent)\b'},
    {'slug': 'java8', 'name': 'Java 8: Streams, Lambdas & Practice', 'icon': 'λ', 'desc': 'Lambdas, functional interfaces, Stream API, Optional, collectors and stream coding practice.',
     'kw': r'\b(java ?8|streams?|lambda|functional interface|predicate|function<|supplier|consumer|bifunction|optional|method reference|collectors?|groupingby|partitioningby|flatmap|map\(|filter|reduce|foreach|default method|static method in interface|parallel stream|intermediate|terminal operation|date ?time api|localdate|stream api)\b'},
    {'slug': 'programming', 'name': 'Programming Practice', 'icon': '⌨️', 'desc': 'Java 8 Stream coding questions with answers you can run: strings, numbers, collections, senior-level problems and concepts.',
     'kw': r'(?!x)x'},   # filled only from programming_practice.txt
    {'slug': 'modern-java', 'name': 'Modern Java (11, 17, 21)', 'icon': '🆕', 'desc': 'Records, sealed classes, pattern matching, text blocks, virtual threads, migration.',
     'kw': r'\b(java ?(9|10|11|12|13|14|15|16|17|19|20|21|23|25)|records?|sealed|pattern matching|text blocks?|switch expression|virtual threads?|sequenced collection|var keyword|jshell|module system|jpms|structured concurrency|scoped value|lts)\b'},
    {'slug': 'concurrency', 'name': 'Multithreading & Concurrency', 'icon': '🧵', 'desc': 'Threads, synchronization, locks, executors, CompletableFuture, deadlocks.',
     'kw': r'\b(threads?|multithread\w*|multi-thread|concurren\w*|synchroniz\w*|volatile|deadlock|livelock|starvation|race condition|lock|reentrantlock|readwritelock|semaphore|countdownlatch|cyclicbarrier|executor|thread ?pool|callable|future|completablefuture|forkjoin|atomic|wait\(\)|notify|join\(\)|sleep|daemon|runnable|thread[- ]safe|threadlocal|happens-before|async)\b'},
    {'slug': 'executors', 'name': 'Executor Framework', 'icon': '🏊', 'desc': 'Thread pools from easy to senior level: concepts and real scenarios, with examples you can run.',
     'kw': r'(?!x)x'},   # filled only from executor_framework.txt
    {'slug': 'advanced', 'name': 'Advanced Interview Questions', 'icon': '🎯', 'desc': 'Senior-level Kafka, microservices, payments, concurrency and concurrent collections, with examples you can run.',
     'kw': r'(?!x)x'},   # filled only from advanced_questions.txt
    {'slug': 'project-answers', 'name': 'Project Interview Answers', 'icon': '💼', 'desc': 'Spoken answers to "how did you do it in your project" questions: architecture, microservices, database, messaging, cloud, incidents, team role, Spring Security and JWT.',
     'kw': r'(?!x)x'},   # filled only from project_answers.txt
    {'slug': 'hibernate-struts', 'name': 'Hibernate & Struts', 'icon': '🏢', 'desc': 'What companies with older Java applications ask: Hibernate in depth, Struts 1 and 2, security, and the move to Spring Boot.',
     'kw': r'(?!x)x'},   # filled only from hibernate_struts.txt
    {'slug': 'jvm', 'name': 'JVM, Memory & GC', 'icon': '⚙️', 'desc': 'JVM architecture, class loading, heap/stack/metaspace, garbage collection, performance tuning.',
     'kw': r'\b(jvm|garbage|gc|g1|zgc|heap|stack memory|metaspace|permgen|classloader|class loader|class loading|memory leak|outofmemory|stackoverflow|jit|bytecode|young generation|old generation|eden|survivor|program counter|heap dump|thread dump|profil\w*|memory model|string pool|stack|call stack|stack size|stackoverflowerror)\b'},
    {'slug': 'design-patterns', 'name': 'Design Patterns & SOLID', 'icon': '🧩', 'desc': 'SOLID, GoF patterns, clean design.',
     'kw': r'\b(design patterns?|solid|single responsibility|open[- ]closed|liskov|interface segregation|dependency inversion|singleton|factory|abstract factory|builder pattern|builder|prototype pattern|adapter|decorator|facade|proxy pattern|observer|strategy|template method|command pattern|chain of responsibility|composite|state pattern|mvc pattern|dry|kiss|yagni|composition over inheritance)\b'},
    {'slug': 'spring', 'name': 'Spring Core & Spring Boot', 'icon': '🌱', 'desc': 'IoC/DI, beans, scopes, annotations, auto-configuration, profiles, actuator, transactions.',
     'kw': r'\b(spring|springboot|spring boot|bean|beans|ioc|dependency injection|autowir\w*|injection|@component|@service|@repository|@controller|@restcontroller|@configuration|@bean|@value|@qualifier|@primary|@scope|scope|prototype|application\.properties|application\.yml|profiles?|actuator|auto[- ]?configuration|starter|@transactional|transaction propagation|aop|aspect|@springbootapplication|dispatcherservlet|applicationcontext|beanfactory|circular dependenc\w*|lazy|@async|@scheduled|webflux|resttemplate|webclient|exception handler|@controlleradvice|validation)\b'},
    {'slug': 'rest-api', 'name': 'REST API Design', 'icon': '🔌', 'desc': 'HTTP methods, status codes, idempotency, versioning, pagination, error handling.',
     'kw': r'\b(http|https|[45]\d\d|api|apis|rest|restful|http methods?|get vs post|put vs patch|status codes?|idempoten\w*|api versioning|pagination|hateoas|content negotiation|swagger|openapi|endpoint|request ?body|path ?variable|request ?param|@requestmapping|@getmapping|cors|graphql|grpc|soap)\b'},
    {'slug': 'security', 'name': 'Security, JWT & OAuth', 'icon': '🔐', 'desc': 'Spring Security, JWT, OAuth2/OIDC, OWASP, authentication flows.',
     'kw': r'\b(security|spring security|jwt|json web token|oauth|oauth2|oidc|openid|authenticat\w*|authoriz\w*|token|refresh token|access token|csrf|xss|sql injection|owasp|mtls|tls|ssl|encrypt\w*|hash(ing)? password|bcrypt|cors|session|cookie|keycloak|saml|rbac|filter chain|securityfilterchain|principal|role)\b'},
    {'slug': 'hibernate', 'name': 'Hibernate & JPA', 'icon': '🗃️', 'desc': 'Entities, relationships, fetch types, caching, N+1, transactions, Spring Data JPA.',
     'kw': r'\b(hibernate|jpa|orm|entity|@entity|@table|@id|@column|session ?factory|session|lazy loading|eager|fetch ?type|n\+1|n plus one|first level cache|second level cache|hql|jpql|criteria|cascade|onetomany|manytoone|manytomany|onetoone|@onetomany|@manytoone|dirty checking|persistence context|entitymanager|spring data|jparepository|crudrepository|saveandflush|flush|optimistic lock|pessimistic lock|@version|merge|persist|detached|get vs load|inheritance mapping|@transient|@query)\b'},
    {'slug': 'database', 'name': 'Databases & SQL', 'icon': '🛢️', 'desc': 'SQL queries, joins, indexes, normalization, transactions, isolation, NoSQL.',
     'kw': r'\b(sql|database|query|queries|join|joins|index|indexes|indexing|normaliz\w*|denormaliz\w*|acid|isolation level|transaction isolation|dirty read|phantom|deadlock in database|stored procedure|trigger|view|primary key|foreign key|unique key|group by|having|window function|cte|rank|dense_rank|row_number|nth highest|second highest|salary|employee|department|union|subquery|partition|sharding|replication|nosql|mongodb|redis|cassandra|dynamodb|oracle|mysql|postgres|explain plan|delete vs truncate|truncate|table|tables|rows?|columns?)\b'},
    {'slug': 'microservices', 'name': 'Microservices', 'icon': '🧱', 'desc': 'Architecture, communication, API gateway, discovery, resilience, Saga, observability.',
     'kw': r'\b(microservices?|micro service|monolith|api gateway|gateway|service discovery|eureka|config server|circuit breaker|resilience4j|hystrix|fallback|retry|bulkhead|rate limit|saga|orchestration|choreography|distributed transaction|two[- ]phase commit|2pc|outbox|cqrs|event sourcing|feign|load balanc|service mesh|istio|distributed tracing|sleuth|zipkin|correlation id|observability|strangler|polyglot|inter[- ]service|synchronous and asynchronous|12[- ]factor)\b'},
    {'slug': 'messaging', 'name': 'Kafka & Messaging', 'icon': '📨', 'desc': 'Kafka topics, partitions, consumer groups, delivery semantics, RabbitMQ, event-driven design.',
     'kw': r'\b(kafka|topic|partition|consumer group|producer|consumer|offset|broker|zookeeper|kraft|rabbitmq|activemq|jms|message queue|messaging|event[- ]driven|dead letter|dlq|exactly[- ]once|at[- ]least[- ]once|pub/?sub|sqs|sns|kinesis)\b'},
    {'slug': 'payments', 'name': 'Payment Systems', 'icon': '💳', 'desc': 'Idempotent payments, sagas, refunds, ledgers, gateway timeouts and payment security.',
     'kw': r'\b(payment gateway|payment system|payment service|refund|ledger|chargeback|double charg|idempotency key|pci)\b'},
    {'slug': 'system-design', 'name': 'System Design', 'icon': '🏗️', 'desc': 'Scalability, caching, CAP, sharding, rate limiting, high-level designs.',
     'kw': r'\b(system design|design a|design an|scalab\w*|high availability|cap theorem|consistency|eventual consistency|quorum|caching|cache|cdn|load balancer|horizontal scaling|vertical scaling|sharding|consistent hashing|rate limit|url shortener|back[- ]of[- ]the[- ]envelope|estimation|latency|throughput|sla|slo|sli|disaster recovery|search system|id generation|bloom filter|leader election)\b'},
    {'slug': 'aws', 'name': 'AWS & Cloud', 'icon': '☁️', 'desc': 'IAM, VPC, EC2, S3, RDS, Lambda, ECS, messaging, monitoring and cost.',
     'kw': r'\b(aws|amazon|ec2|s3|iam|vpc|subnet|security group|nacl|rds|aurora|dynamodb|lambda|api gateway aws|cloudwatch|cloudfront|route ?53|elb|alb|nlb|auto ?scaling|ecs|eks|fargate|ecr|cloudformation|terraform|sqs|sns|eventbridge|kms|secrets manager|cloud|azure|gcp)\b'},
    {'slug': 'devops', 'name': 'Docker, Kubernetes & CI/CD', 'icon': '🐳', 'desc': 'Containers, images, Dockerfiles, Compose, Kubernetes, Jenkins and deployments.',
     'kw': r'\b(docker|dockerfile|container|image|docker[- ]compose|kubernetes|k8s|pod|deployment|replicaset|statefulset|daemonset|helm|kubectl|ingress|configmap|secret|namespace|jenkins|ci/cd|cicd|pipeline|blue[- ]green|canary|rolling update|devops|maven|gradle|sonar)\b'},
    {'slug': 'git', 'name': 'Git & Version Control', 'icon': '🔀', 'desc': 'Git commands, branching, merge vs rebase, undo, recovery.',
     'kw': r'\b(git|github|gitlab|rebase|cherry[- ]pick|stash|reflog|bisect|gitignore|pull request|git (merge|commit|branch|push|pull|fetch|tag|reset|revert|clone|log|diff|status|squash)|worktree|submodule|subtree|rerere|branching strateg\w*)\b'},
    {'slug': 'testing', 'name': 'Testing (JUnit, Mockito)', 'icon': '🧪', 'desc': 'Unit, integration and contract testing; JUnit, Mockito, Spring Boot tests.',
     'kw': r'\b(test|tests|testing|junit|mockito|mock|stub|spy|@mock|@injectmocks|@springboottest|@webmvctest|@datajpatest|testcontainers|assert|tdd|bdd|integration test|unit test|contract test|coverage|cucumber|selenium|jest|react testing library)\b'},
    {'slug': 'frontend', 'name': 'React & Frontend', 'icon': '⚛️', 'desc': 'JavaScript, TypeScript, React, hooks, state, performance, browser, animations.',
     'kw': r'\b(react|javascript|js|typescript|hooks?|usestate|useeffect|usememo|usecallback|useref|redux|context api|jsx|virtual dom|component|props|state management|dom|browser|event loop|promise|async/await|closure|hoisting|css|html|frontend|front end|framer|animation|next\.?js|angular|webpack|vite|spa|ssr)\b'},
    {'slug': 'web-legacy', 'name': 'Servlets, JSP & Struts', 'icon': '🕸️', 'desc': 'Servlet lifecycle, JSP, Struts framework.',
     'kw': r'\b(servlet|jsp|struts|actionform|action class|dispatchaction|web\.xml|tiles|filter in servlet|session tracking|requestdispatcher|sendredirect|forward)\b'},
    {'slug': 'dsa', 'name': 'DSA & Coding Problems', 'icon': '🧮', 'desc': 'LeetCode-style problems with Java solutions: arrays, strings, trees, graphs, DP.',
     'kw': r'\b(lc ?\d+|leetcode|array|two sum|substring|palindrome|anagram|linked list|reverse|binary tree|bst|binary search|graph|bfs|dfs|dynamic programming|\bdp\b|sliding window|two pointers?|backtracking|trie|union[- ]find|topological|intervals?|greedy|subarray|subsequence|matrix|permutation|combination|fibonacci|factorial|prime|sort(ing)? algorithm|bubble sort|merge sort|quick sort|time complexity|big o|kth|missing number|min stack|monotonic stack|priority queue|min[- ]heap|max[- ]heap|using a stack)\b'},
]

TOPIC_BY_SLUG = {t['slug']: t for t in TOPICS}
def _compile(kw):
    kw = re.sub(r'\)\\b$', r')(?:s|es|er|ers|ing|ed|ion)?(?!\\w)', kw)
    kw = re.sub(r'^\\b\(', r'(?<!\\w)(', kw)
    return re.compile(kw, re.I)


_RX = {t['slug']: _compile(t['kw']) for t in TOPICS}

# Some words are too generic on their own; give them half weight
SECTION_HINTS = [
    (r'microservice', 'microservices'), (r'spring ?boot|springboot', 'spring'), (r'hibernate|jpa', 'hibernate'),
    (r'struts|jsp|servlet', 'web-legacy'), (r'design pattern', 'design-patterns'), (r'java ?8|stream', 'java8'),
    (r'\bgit\b', 'git'), (r'sql|database', 'database'), (r'practice code', 'java8'), (r'kafka', 'messaging'),
    (r'multithread|concurren\w*|thread', 'concurrency'), (r'collection', 'collections'), (r'core java', 'core-java'),
    (r'hr interview|production', 'behavioral'), (r'docker|kubernetes|container', 'devops'), (r'aws|cloud', 'aws'),
    (r'react|javascript|frontend|typescript', 'frontend'), (r'security|jwt|oauth|owasp', 'security'),
    (r'test', 'testing'), (r'jvm|garbage|memory', 'jvm'), (r'leetcode|arrays and hashing|two pointers|sliding window|linked list|trees|graphs|dynamic programming|backtracking|heap|intervals|greedy|binary search|stack', 'dsa'),
    (r'system design', 'system-design'), (r'rest api|spring mvc', 'rest-api'), (r'java 1[17]|java 21|modern java', 'modern-java'),
]


def classify(q, section, chapter, default, text=''):
    scores = {}
    ql = q.lower()
    for slug, rx in _RX.items():
        s = 3.0 * len(set(m.group(0).lower() for m in rx.finditer(ql)))
        s += 0.8 * min(4, len(set(m.group(0).lower() for m in rx.finditer(text.lower()))))
        if s:
            scores[slug] = s
    ctx = f'{section} {chapter}'.lower()
    for pat, slug in SECTION_HINTS:
        if re.search(pat, ctx):
            scores[slug] = scores.get(slug, 0) + 1.5
            break
    if default:
        scores[default] = scores.get(default, 0) + 4
    if re.match(r'(?i)^lc ?\d+', q):
        return 'dsa'
    # coding exercise phrasing with streams -> java8
    if re.search(r'(?i)using (java ?8 )?streams?|stream api', q):
        scores['java8'] = scores.get('java8', 0) + 4
    if re.search(r'(?i)\blist of\b.*\b(objects?|integers?|strings?|numbers?|employees?|persons?|products?|orders?)\b|\bstreams?\b|group ?by operation', q) and not re.search(r'(?i)\b(sql|table|query|database)\b', q):
        scores['java8'] = scores.get('java8', 0) + 4
    if not scores:
        return default or 'core-java'
    return max(scores.items(), key=lambda kv: kv[1])[0]
