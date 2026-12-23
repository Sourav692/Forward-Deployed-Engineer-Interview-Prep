# Resilient API Integrations With Python

Build one ticket-service client through four phases. Learn, edit Python code, inspect failures, and check your work inside Jupyter notebooks. The core has seven notebooks. Setup and two optional extensions sit outside that count.

Start with [setup](SETUP.md), then open [00 · Set Up and Read One Ticket](notebooks/00_setup.ipynb). Use the root `.venv` kernel. The default exercises run locally with fictional tickets and public fixture tokens. They need no external account, API key, Docker service, or manually started server. This course has no website routes.

## Follow the Four Phases

| Phase | Notebook | What You Build |
| --- | --- | --- |
| 1. Make one request you can trust | [01 · Requests and Failures](notebooks/01_requests_and_failures.ipynb) | Classify observations before deciding whether to repeat a request |
| 1. Make one request you can trust | [02 · A Small Reusable Client](notebooks/02_a_small_reusable_client.ipynb) | Reuse and close a client, validate replies, and reject late results |
| 2. Recover safely | [03 · Bounded Retries](notebooks/03_bounded_retries.ipynb) | Give selected retries, jitter, and waiting one owner and one budget |
| 2. Recover safely | [04 · Rate Limits and Retry-After](notebooks/04_rate_limits_and_retry_after.ipynb) | Honour seconds and HTTP-date hints without another retry loop |
| 3. Fetch records and write safely | [05 · Collect Several Pages](notebooks/05_pagination.ipynb) | Collect an immutable snapshot in memory without cycles or budget resets |
| 3. Fetch records and write safely | [06 · Safe Writes and Diagnostics](notebooks/06_safe_writes_and_diagnostics.ipynb) | Recover supported writes and emit diagnostic evidence without raw secrets |
| 4. Combine and explain | [07 · Independent Ticket Client](notebooks/07_ticket_client_capstone.ipynb) | Connect the components, adapt a changed schema, and explain the results |

These phases describe learning order, not a fixed number of days. Stop between notebook sections when needed. Completion times have not been measured with learners.

## Work Inside the Notebook

Read the short explanation, predict the example, and run the supplied setup cells. Edit the cells marked as exercises. Run the following checks after every change. An unfinished notebook reports **INCOMPLETE** with the failing behaviour. Running all its demonstration cells successfully does not establish completion.

Every notebook starts in a fresh kernel. Clearly labelled components from earlier lessons are supplied so you do not need to copy a growing client or execute other notebooks first. You write the current lesson's implementation in its cells. No core lesson requires editing a `.py` file. Rerun an edited definition and its checks. Restart the kernel and run all cells before considering the notebook finished.

Use the hints after an attempt. The final link in each notebook opens its separate reference. The reference uses the same exercises and behavioural checks. Keep it closed during an independent attempt. The [verification commands](SETUP.md#verify-your-notebook) check the explicitly selected notebook and never fall back to an answer.

Prerequisites are Python functions, dictionaries, lists, exceptions, classes, and basic notebook use. The setup notebook provides an optional HTTP bridge. The same fictional ticket service runs through every example.

## Add an Extension When You Need It

- [08 · Resumable Checkpoints](notebooks/08_resumable_checkpoints.ipynb) adds persistent page progress, interruption recovery, and atomic local publication. It can follow notebook 05. Finish its extended capstone checks after notebook 07.
- [09 · Debugging and Interview Practice](notebooks/09_debugging_and_interview_practice.ipynb) reproduces nested retries, repairs their attempt and budget ownership, and links to the full mock interview pack.

Core completion covers in-memory pagination. Extended completion also covers persistent resume. Neither certifies strict in-flight cancellation, durable provider idempotency keys, competing checkpoint writers, or a fleet-wide quota policy. Read the [declared source and guarantee limits](REFERENCES.md).

The optional [24-question bank](interview/questions.md), [separate answers](interview/answer-key.md), [mock interview](interview/mock-interview.md), and [remediation map](interview/remediation.md) retain their R01–R06 identities. `course.json` maps those objectives to the new notebooks. Interview performance needs a separate observed assessment.

## Earlier Sessions and Authoring

The earlier six-session Python labs and offline theory remain under `sessions/` for existing links, regression checks, and the optional combined project's importable interface. They are supplementary material. Follow the notebook table above for the new course. Existing R01–R06 session and objective IDs remain stable.

Reusable prerequisite modules are generated from tagged reference notebook cells. Python remains for the fictional service, shared infrastructure, checks, and compatibility consumers. Authors follow the notebook-first exception in the [shared authoring contract](../crash-course-kit/AUTHORING.md#notebook-first-integrations-course) and the [course authoring notes](AUTHORING.md). Do not maintain separate handwritten Python answers.

The notebooks and checks are authored. Human usability, completion timing, and independent interview calibration remain pending. Keep personal work and timings under ignored `.crash-course-artifacts/learner/` paths using the [measurement guidance](MEASUREMENTS.md).
