# Runtime — the full rules

## Performance
- Aggregate in the database; never read rows to count them in application code. Page every list, within the page-size ceiling (Project values: Limits and retention). If the product has dashboards, cache a dashboard answer for its refresh interval.
- Split client routes. Check the entry bundle size after adding a dependency.
- Database: for an important query, read the generated SQL and the execution plan. Select only the needed columns and project to the DTO. Use no-tracking reads where nothing is written. Avoid accidental lazy loading, N+1 queries and extra round trips; batch where it fits. Add no index without knowing its cost and purpose.
- Backend: know whether an operation is CPU-bound or I/O-bound before choosing how to run it. Do not wrap synchronous work in `Task.Run` to look asynchronous. Stream a large body with bounded buffers. Use one pooled `HttpClient` (`IHttpClientFactory`), never one per request.
- Every call to an outside system has a timeout, a retry policy with backoff, a circuit breaker where it pays, an idempotency key where a duplicate would matter, the correlation id, structured logging and an explicit failure state. It never blocks indefinitely.
- Client: optimize a measured bottleneck only, with no blanket memoization. Server-page and virtualize a large list. A layout answers to the space its component has (a container query), not the window width. Debounce search. Polling is a last resort, bounded and paused while the tab is hidden.
- Budgets (Project values: Performance targets) come from a real requirement and a production measurement, never from an example. Never judge by the average: use P50/P95/P99, error rate, throughput, database and external-call time, queue time, CPU, memory, connections, cache hit rate and job failures. Compare the same workload before and after, explain a regression before release, and never claim "faster" without a measurement and its denominator. Test load, peak, stress, endurance, concurrency, large data, slow partners, database degradation, poor networks and offline sync at production scale.
- When performance conflicts with anything else: security, then correctness, then data integrity, then reliability, then performance, then maintainability. An authoritative decision never moves to the client to save server CPU.
- Each of these anti-patterns is a finding: `SELECT *`, N+1, an unbounded query, a huge response, loading a whole table, accidental lazy loading, a blocking external or async call, a repeated expensive calculation, polling where a push exists, a large render, a duplicated API call, uncontrolled retries, a non-idempotent job, an unbounded queue, a cache without invalidation, business logic moved to the client for convenience, and a response field that exists only because another API has it.
- Before a significant feature is built, the spec states what the server does, what the client does, why, the security considerations, what data reaches the client, the performance benefit and how the server validates. Before it is called done, answer:
  - Is the response larger than needed? Are there needless calls? Is paging enforced? Is an entity or a field the contract forbids on the wire?
  - How many queries run? Is there an N+1?
  - Is the work CPU- or I/O-bound? Is the cache invalidated?
  - Can safe computation move to the client, and does the layout answer to its container?
  - Can a partner slow the request?
  - What happens at 10 times the users and 10 times the data?
  - Is every authoritative decision still on the server?

## Independent work runs together — from the page to the database
A page of several sections should not wait on one backend call after another. The client calls its own backend's APIs together. Inside them, the logic, the repositories and the unit of work run together too, without breaking the business rules. What can run in parallel does; what must run in sequence does. The rule covers the project's own path, not only the outside systems.

Why each qualifier is there:
- **Timings**: with enough capacity, three independent reads of 200, 400 and 600 ms take about 1,200 ms in sequence and about 600 ms together. With separate requests the first section shows after 200 ms; with one composed endpoint all three show after about 600 ms.
- **A section is not an endpoint**: separate requests give each section its own cache, refresh, error state and progressive drawing. One composed endpoint can remove duplicated reads and request overhead, or give the sections one consistent snapshot. Both are good designs; the data and the measurement choose, never the number of boxes on the screen.
- **On the client**, the query library runs the queries of one screen together. A waterfall comes from a query enabled only after another's answer, or from awaiting one call before starting the next. Cancellation and the cache key keep an outdated answer off the screen.
- **One `DbContext` is never used by two operations at once.** Entity Framework refuses it, and two repositories of one unit of work share that context even when their queries look unrelated. Separate contexts can read different snapshots, so they fit reads that may disagree for a moment, never a business command.
- **One transaction owner**: running writes together through separate units of work breaks the command's atomicity. The writes of one command stay in its one save.
- **Concurrency is not free**: every concurrent request takes a connection, CPU and locks. One user's wait can fall while the system's capacity falls if the database is overloaded. Hence the bound sized to the pool, and the load test before "faster" is claimed.
- **Small synchronous calculations stay plain calls.** Wrapping them in a task adds overhead and shows nothing.

## Real-time, background jobs, search and messaging
- If the project has a real-time channel: one authorized hub that holds no rule and calls the same services as HTTP; the server decides every group membership by a permission check; a broadcast goes only to the audience that needs it, never with a secret or an unfiltered personal payload.
- If the project has a background-job runner: its dashboard is off outside the local environment unless a setting turns it on; a job declares its overlap and retry rules as data; a job's arguments are ids, never a credential, a personal payload or a file; the runner is reached only through one queue interface.
- If the project has a search store: it is never the authoritative store of anything; one module owns it and retention is a setting.
- If the project has a message broker: it delivers the outbox, the outbox row stays the authority until the target confirms, and every consumer is idempotent. Add no other broker without the lead's word, its contract written first.

## Technical logs and business audit are two things
- Technical logging is errors, warnings, information, performance, integration failures and exceptions. It is structured, with the correlation id. It never holds a large body by default, and never a password, token, secret or connection string. Logging never becomes the performance problem.
- Business audit is who did what: an entity created, a state changed, an outside system called, an approval granted. It is authoritative, reliable and separately queryable. A debug log is never the business audit trail.
- Bodies are masked unless a decided exception says otherwise (Project values: Accepted risks). There is one shared list of sensitive fields, one masking function and one hidden-value marker, in one shared place (Project values: Solution layout and allowed dependencies). No other masking or redaction rule is added beside them. Retention of each log is a setting (Project values: Limits and retention).
