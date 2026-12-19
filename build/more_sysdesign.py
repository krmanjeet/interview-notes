"""System design: short answers with one diagram each from the System Design Interview PDF
in the notes folder (images are extracted at build time, see BOOK_FIG_REFS in build.py)."""

T = 'system-design'

ITEMS = [
    dict(topic=T, q='System design: how do you scale a web app from one server to millions of users?', md='''
![Scaled web architecture](book:scale)

- Split web tier and DB; put a **load balancer** in front of many **stateless** web servers (sessions in Redis/DB).
- DB: primary for writes, **read replicas** for reads; later **shard**.
- **Cache** hot reads (Redis); **CDN** for static files.
- **Message queue** + workers for slow jobs.
- Multiple data centers with geo-DNS; logging, metrics, automation.
'''),
    dict(topic=T, q='System design: a framework for answering any system design interview question.', md='''
1. **Clarify** (5 min): users, features in scope, scale (DAU, QPS, data size), latency/consistency needs.
2. **Estimate**: QPS = DAU × requests ÷ 86,400 (peak ≈ 2–3×); storage = items/day × size × retention.
3. **High-level design**: APIs, main components, data flow; get agreement.
4. **Deep dive** on 2–3 hard parts (bottleneck, hot keys, consistency).
5. **Wrap up**: failures, monitoring, scaling next steps, trade-offs.

| Number to remember | Value |
|---|---|
| Seconds per day | ~86,400 (≈10^5) |
| Memory read vs disk seek | ~100 ns vs ~10 ms |
| 1M req/day | ≈ 12 QPS |
'''),
    dict(topic=T, q='System design: design a rate limiter.', md='''
![Rate limiter design](book:ratelimiter)

- Place it in the **API gateway / middleware**; rules in config, counters in **Redis** (shared by all servers).
- Algorithms: **token bucket** (allows bursts), leaky bucket (smooth rate), fixed window (simple, edge bursts), **sliding window log/counter** (accurate).
- Atomic update with a Lua script or `INCR` + `EXPIRE`.
- Over the limit → **429** + `Retry-After`, `X-RateLimit-Remaining` headers; optionally queue the request.
- Multi-DC: local counters with sync, or sticky routing per user.
'''),
    dict(topic=T, q='System design: what is consistent hashing and why is it used?', md='''
![Hash ring with keys mapped to servers](book:hashring)

- Servers and keys are hashed onto the same **ring**; a key belongs to the next server clockwise.
- Adding/removing a server moves only ~1/N of the keys (plain `hash % N` moves almost all).
- **Virtual nodes** (many points per server) even out the load and handle different server sizes.
- Used in: DynamoDB/Cassandra partitioning, distributed caches, load balancers.
'''),
    dict(topic=T, q='System design: design a distributed key-value store.', md='''
![Read path with memory cache, Bloom filter and SSTables](book:kvread)

- **Partition** with consistent hashing; **replicate** to N nodes (next N on the ring).
- Tunable consistency: **quorum** W + R > N gives strong reads (e.g. N=3, W=2, R=2).
- Conflicts: versioning with **vector clocks** or last-write-wins.
- Failures: gossip for membership, **hinted handoff** (temporary), **Merkle trees** for anti-entropy repair.
- Storage: write to commit log + memtable → flush to **SSTables**; reads check cache, then a **Bloom filter** to skip SSTables.
- CAP: choose AP (available, eventually consistent) or CP per use case.
'''),
    dict(topic=T, q='System design: generate unique IDs in a distributed system.', md='''
![Snowflake ID bits converted back to a timestamp](book:snowflake)

| Option | Trade-off |
|---|---|
| DB auto-increment | single point, hard to scale |
| UUID | no coordination, 128-bit, not sortable |
| Ticket server | central bottleneck |
| **Snowflake** (64-bit) | sortable by time, no coordination |

Snowflake = 1 sign bit + 41-bit timestamp (ms) + 5-bit datacenter + 5-bit machine + 12-bit sequence (4096 ids/ms per machine). Needs synced clocks (NTP).
'''),
    dict(topic=T, q='System design: design a URL shortener.', md='''
![Redirect flow through load balancer, cache and database](book:urlredirect)

- APIs: `POST /api/v1/shorten {longUrl}` → short code; `GET /{code}` → **301** (cached by browser) or **302** (track every click).
- Code: unique id (Snowflake/DB sequence) → **base62** (7 chars ≈ 3.5 trillion). Alternative: hash + collision check.
- Storage: `code → longUrl` table; read-heavy, so **cache** hot codes in Redis.
- Scale: reads ≫ writes; replicate DB, shard by code; rate limit creation; analytics via async events.
'''),
    dict(topic=T, q='System design: design a web crawler.', md='''
![Crawler pipeline from seed URLs to URL frontier](book:crawler)

- Flow: seed URLs → **URL frontier** → HTML downloader (with DNS cache) → parser → content-seen check → link extractor → URL filter → URL-seen check → back to frontier.
- **Politeness**: one queue per host, delay between requests, respect `robots.txt`.
- **Priority**: rank URLs (PageRank, freshness) into priority queues.
- Dedup: content fingerprints (hash), URL-seen via Bloom filter.
- Avoid spider traps (max depth/length), handle failures with retries; scale out downloaders.
'''),
    dict(topic=T, q='System design: design a notification system (push, SMS, email).', md='''
![Notification system with queues, workers and retries](book:notify)

- Services call a **notification service** (auth + rate limit) that loads user settings/device tokens and templates.
- One **queue per channel** (iOS, Android, SMS, email) so one slow provider does not block others.
- **Workers** call providers (APNs, FCM, Twilio, SES); on failure **retry** with backoff, then DLQ.
- Store a **notification log**; dedupe by event id (at-least-once delivery).
- Respect opt-out settings and rate limits per user; track sent/delivered/clicked events.
'''),
    dict(topic=T, q='System design: design a news feed (publishing and reading).', md='''
![Feed publishing with fanout service and message queue](book:feedpublish)

![Feed retrieval with feed cache, user cache and CDN](book:feedread)

- **Publish**: save post → **fanout** to followers' feed caches via queue workers.
- **Fanout on write** (push): fast reads, slow for celebrities. **Fanout on read** (pull): for celebrities. Use a **hybrid**.
- Feed cache stores only post ids; hydrate with user/post caches; media from CDN.
- Paginate with a cursor; rank later (ML) if needed.
'''),
    dict(topic=T, q='System design: design a chat system (1:1 and group).', md='''
![Chat architecture: stateless API, stateful chat servers, KV store](book:chat)

- Clients keep a **WebSocket** to a chat server (stateful); login, profile, etc. via normal HTTP APIs (stateless).
- **Service discovery** picks the best chat server for a client.
- Message flow: sender → chat server → id generator → **message sync queue** → recipient's chat server (or push notification if offline).
- Store messages in a **key-value store** (Cassandra/HBase) keyed by channel + time-ordered message id.
- Presence: heartbeats; publish online/offline changes to friends.
- Multiple devices: each device tracks its last seen message id.
'''),
    dict(topic=T, q='System design: design search autocomplete (typeahead).', md='''
![Trie with top queries cached on each node](book:trie)

- Data structure: **trie**; cache the **top-k** queries at each node so a lookup is O(prefix length).
- Build the trie **offline** (weekly/daily) from aggregated query logs; serve from memory / a trie cache; store it in a document or KV store.
- Browser caches results; send requests after a short debounce.
- Scale: shard by prefix (balanced by traffic, not alphabet); filter unsafe terms.
'''),
    dict(topic=T, q='System design: design a video platform like YouTube (upload and streaming).', md='''
![Video upload: original storage, transcoding, CDN, metadata](book:videoupload)

- Upload to **object storage** (pre-signed URLs, resumable chunks); metadata to DB + cache.
- **Transcoding** pipeline (DAG of tasks) → multiple resolutions/codecs → transcoded storage → **CDN**.
- Streaming via adaptive bitrate (HLS/DASH) directly from the CDN.
- Completion queue + handler update metadata asynchronously.
- Cost: serve popular videos from CDN, long-tail from own servers; encode rare videos on demand.
'''),
    dict(topic=T, q='System design: design file storage and sync like Google Drive.', md='''
![Drive architecture: block servers, cloud storage, metadata, notifications](book:drive)

- Files split into **blocks** (e.g. 4 MB), compressed + encrypted, stored in object storage; only **changed blocks** upload (delta sync).
- **Metadata DB** (strong consistency) tracks files, versions, blocks; metadata cache in front.
- **Notification service** (long polling/WebSocket) tells other devices to sync; offline clients get queued changes.
- Conflicts: first write wins, the other becomes a "conflicted copy".
- Old versions and cold data move to cheaper storage.
'''),
]
