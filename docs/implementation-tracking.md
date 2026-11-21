# Implementation tracking

Last updated: 2026-11-21
Status owner: repo-tracked source of truth for cross-machine agent handoff

This is the portable implementation/status record, independent of machine-local agent sessions.
Start here before re-discovering project status from the codebase.

Use this file to answer: **"What should we do next?"** without first re-reading the whole codebase. For detailed backlog coverage, use [`../ROADMAP.md`](../ROADMAP.md) as the companion checklist.

## Source-of-truth contract

- `docs/implementation-tracking.md` is the sole mutable status authority: current status, latest verification, known gaps, recommended sequence, and the shipped/completed milestone index.
- `ROADMAP.md` is the detailed roadmap/checklist backlog: broader v1 scope, deferred items, and definition of done.
- If both files mention the same item, this file decides current priority and freshness; update `ROADMAP.md` afterward so the checklist does not drift.
- `docs/README.md` is the documentation router and full lifecycle policy. Substantive terminal initiative detail moves to `docs/completed/<initiative-slug>.md`; those records preserve history but never own current status.
- Machine-local agent sessions and temporary handoffs do not override this portable baseline.

## How to use this file

- Start here when the user asks what to do next, what is incomplete, or what changed since another machine/session.
- Update this file when a workflow meaningfully changes project completion, next priorities, or known gaps.
- Keep it factual: record implemented behavior, verification evidence, and remaining risk separately.
- Prefer short entries with links to code/docs/tests instead of long narrative.
- Treat uncommitted work as active, feature-branch work as implemented but not integrated, merged and verified product behavior as shipped, and hosted behavior as production-verified only after a deployment smoke.
- When work becomes terminal, update current behavior docs, compact substantive history under `docs/completed/`, replace active detail with a concise checked index row, remove stale gap/priority language, and update `ROADMAP.md` in the same change.
- Existing historical material is grandfathered and may be compacted incrementally; do not perform a large archive migration while handling an unrelated task.
- Do not use this file for secrets, local `.env` values, or machine-specific runtime state.

## Assistant model version retirement

- [ ] **Implemented locally (2026-11-21); hosted migration and rollout pending:** every Luna, Sol,
  and Astra reference now uses the latest version of its line. The catalog is `gpt-6-luna`,
  `gpt-6.2-sol`, `gpt-6.2-astra` (all three exposed, picker order `gpt-6.2-sol`, `gpt-6-luna`,
  `gpt-6.2-astra`). `gpt-5.6-luna`, `gpt-5.6-sol`, `gpt-6-sol`, `gpt-6.1-sol`, and `gpt-6-astra`
  are rejected as preferences. Code defaults for `MY_AGENTS_OPENAI_MODEL` and
  `MY_AGENTS_DOCUMENT_WORKSPACE_MODEL` are `gpt-6.2-sol` (were `gpt-5.6-sol`); the fixed RAG
  tool-selection model is `gpt-6-luna` (was `gpt-5.6-luna`). Migration `20261121_0044` moves saved
  assistant/summarization preferences to the successors and must be applied before startup; its
  downgrade is a no-op.
  Operator note: an environment that still sets `MY_AGENTS_GUEST_ASSISTANT_MODEL` to a retired ID
  fails settings validation at startup; `MY_AGENTS_OPENAI_MODEL` and
  `MY_AGENTS_DOCUMENT_WORKSPACE_MODEL` overrides keep working with any provider ID.
  Not done: hosted migration, deployment, live provider call, frontend catalog refetch. Pro mode
  for the GPT-6.2 models is an application assumption.
  [Contract](./product-chat-service/35-assistant-model-preferences.md#2026-11-21-retirement-of-earlier-model-versions).

## Session decision evidence

- [x] **Shipped:** Private answer-input records and bounded, permission-checked prior-turn recall.
  Verified with 1,197 passing tests and clean lint/format. Migration `20261018_0043` and hosted
  rollout remain separate; real-provider fidelity has not been evaluated.
  [Scope, verification, and limitations](./completed/session-decision-evidence.md).

## Current overall status

As of 2026-10-17, the backend baseline includes the General Assistant/RAG Agent split,
default Jev reranking and bounded decisions, model/reasoning preferences, conversation continuity,
workspace image inputs, and one-trial guest policy. Before this documentation update, remote
`main` was `3b6fd23`; remote `develop` and the inspected checkout were `1f654c5`, one interactive
guest-reset commit ahead.
GPT-5.6 normalization, GPT-6 compatibility, and bounded Jev decisions are integrated on both
branches; they are not active implementation tasks. Remote branch state does not prove the
deployed backend SHA.

Backlog reconciliation is validated and recorded in this update. The requested hosted upload,
ingestion, cited answer, and refresh smoke passed on 2026-10-17.
[Evidence and scope](./product-chat-service/41-production-smoke-evidence-2026-10-17.md).
[Session decision evidence](#session-decision-evidence) is implemented and verified locally. Recoverable answers, document-answer reliability,
document preferences/preparation, and private R2 originals are committed on `develop`; hosted
rollout and operational enablement remain separate from repository verification.

### Historical maturity estimates

The estimates below are retained from the earlier product-review snapshot. They have not been
recomputed for the September release and are not current completion metrics or release gates.

| Scope | Status | Completion estimate | Notes |
| --- | --- | ---: | --- |
| Demo-quality product preview | Controlled-alpha ready after latest deploy smoke | 96-98% | Backend and separate frontend now cover the core product loop: account signup with nickname, invite-only groups, manager-only member rosters, personal/group KBs, hidden group-upload staging, publish-request review with readable source previews, route-addressable group management, document ingestion, cited chat, and redacted agent trace/events. Remaining preview risk is mostly hosted redeploy/migration evidence after the latest group/nickname/publish changes, ingestion-worker smoke, and small-host reliability. |
| Production SaaS readiness | Early but hosted | 60-65% | Account lifecycle and group knowledge workflows are good enough for a narrow trusted preview, but production readiness still needs shared rate limits, account deletion/profile management, durable queue/stale-run recovery, hosted ingestion-worker smoke, automated smoke/migration gates, observability cleanup, and production security review. |
| Full AI agents product vision | Early/mid | 35-45% | Current production graph is one general assistant controller that can invoke the RAG Agent retrieval boundary; richer non-RAG tool workflows, scoped instructions, and multi-agent production orchestration remain future milestones. |
| Learning/practice simulated agents | Moved out | Ongoing in separate repo | Simulated-agent practice code now lives in `~/Git/Playground/langgraph-playground`; this repo stays focused on production API/CLI surfaces. |

## Product review verdict — 2026-06-14

It is worth inviting a small number of trusted people to try the product **as a controlled alpha / product preview**, not as a broad public launch. The current version is coherent enough to demonstrate the intended product surface: sign up with a human nickname, create or join invite-only groups, upload small supported documents, request/approve group sharing, ask cited questions, and inspect redacted agent activity.

Recommended framing for testers:

- invite people who can tolerate rough edges and give product feedback;
- ask them to use small Markdown/plain-text/native-text PDF files first;
- tell them not to upload sensitive, regulated, or irreplaceable source files yet;
- keep owner/operator support available for account approval, invite issues, and ingestion failures;
- run a fresh hosted smoke after each deploy before sending the link.

Do **not** position it as production-ready or broadly self-serve yet. The main blockers are operational rather than product-shape blockers: latest migrations/OpenAPI/frontend deployment smoke, external ingestion-worker evidence, account/profile lifecycle gaps, shared rate limiting, production security review, and durable worker/queue recovery.

## Implemented and verified baseline

### Backend/API foundation

- FastAPI app factory and route assembly: `my_agents/api/__init__.py`
- Health endpoint: `GET /health`
- Legacy/dev assistant smoke endpoint: `POST /assistant/chat`
- Product conversation-run surface under `/conversations`
- Auth, groups, documents, knowledge bases, and run events are registered routes.
- HTTP and validation failures preserve `detail` and add stable machine-readable `code`
  values, with specific frontend localization keys for high-value auth, guest-limit,
  upload-size, publish-review, and run-lifecycle failures.
- Opt-in internal Prometheus timing endpoint: `GET /metrics` is exposed only when
  `MY_AGENTS_METRICS_ENABLED=true`.

### Assistant graph

- Production-surface assistant graph lives in `my_agents/agents/general_assistant/`.
- Uses LangGraph `StateGraph` with explicit classification and response nodes.
- Classification is deterministic.
- Product graph now runs a source-selection gate before private KB retrieval; OpenAI mode can use a thin multilingual LLM decision, while deterministic mode keeps an offline fallback and explicit no-retrieval result for bypassed turns.
- After private-knowledge delegation, the RAG Agent now uses fixed `gpt-6-luna` standard/low tool selection to choose focused authorized chunk search or comprehensive document reading. Deterministic mode, invalid tool output, and provider failure retain an offline semantic fallback. The comprehensive branch resolves one authorized personal/group document, prepares bounded coverage, recalls memory, and answers through `respond_full_document`; normal questions stay on focused retrieval.
- Graph version `general-assistant-checkpoint-v2` keeps only compact IDs, retrieval snapshots, offsets, and coverage metadata in persisted execution state; raw full-document text is re-read inside the response node and is not checkpointed.
- OpenAI-backed response generation uses `langchain-openai` / `ChatOpenAI` by default.
- Deterministic mode remains available for tests and offline smoke checks.
- Hosted web search is exposed at the OpenAI response-provider boundary for both `general_assistant` and `research_helper`; the provider prompt, not app-side language-specific keyword hints, decides when the model should call it.
- Opt-in long-term memory V1 is implemented as a Product DB-backed governance/runtime scaffold: settings, memory CRUD, suggest-confirm lifecycle, policy gates, source provenance, source staleness, relevance-minimized context injection, conflict guidance, and redacted run snapshots. The LangGraph-native migration target is documented in `docs/product-chat-service/19-langgraph-native-memory-migration.md`.

### Auth/session foundation

- Email/password signup, plus invitation-token signup for no-account invitees that asks only for nickname/password.
- Nickname signup/member-roster contract is implemented as display-only and duplicate-allowed; deployment handoff should refresh hosted OpenAPI after migration/API/frontend updates land together.
- Local/offline auth email sender boundary for verification and reset messages.
- Hosted Resend HTTP auth email delivery through verified `my-agents.dev`, with SMTP still available for hosts that allow it.
- Email verification token creation and `POST /auth/verify-email`.
- Verified-email login with app-owned opaque session cookie.
- CSRF token support for logout.
- `/auth/me` for current user lookup.
- Password reset request/confirm flow with non-enumerating request responses.
- Password reset revokes existing sessions.
- Password hashes and raw token hashes are not returned by API responses.
- Local in-process auth abuse protection covers repeated signup, bad login, reset request, and invalid lifecycle-token attempts.
- `MY_AGENTS_AUTH_SIGNUP_ENABLED=false` blocks new public-demo signups without changing existing login/session behavior.
- Provider-free guest access is env-gated by `MY_AGENTS_GUEST_ACCESS_ENABLED=false`
  by default. When enabled, public requests never return a code; they either email
  one automatically or enter manual approval according to
  `MY_AGENTS_GUEST_CODE_AUTO_APPROVAL`. `GET /auth/guest/policy` exposes the
  effective public policy. Repo defaults are 24-hour expiry, three conversations,
  twenty prompts, and five document creates/uploads, while deployments may override them.
- `users.user_type` distinguishes `normal`, `root`, and `system` platform privilege
  from registered/guest `account_type`; auth responses expose read-only `user_type`
  and `can_manage_system_knowledge` only for root/system managers, and mutation is
  script-only through `scripts.set_user_type` /
  `scripts.ops account set-user-type`.

### Groups, documents, permissions

- Group creation/list/get.
- Invite-only group membership lifecycle: owner/admin email invitations, opaque token acceptance, no-account invite-token signup, pending invitation management, manager-only accepted-member roster, and non-creating role updates.
- Nickname roster extension keeps member emails out of manager-only rosters and keeps role updates keyed by `user_id`; duplicate nicknames remain display-only.
- Group knowledge publish-request workflow supports personal-KB publication and single-document copy publication into group KBs, with owner/admin approve/reject and source-preview data for review.
- Hidden `team_upload_staging` KBs allow group document uploads to stay private until approval copies the source into the target group KB.
- Document create/list/get.
- Document permission patching.
- Authorization service for read/write/manage/ingest decisions.

### Conversations and runs

- Server-owned conversations, listed newest-first for frontend sidebar recency.
- Persisted user and assistant messages.
- Conversation run endpoint applies deterministic retrieval routing before invoking the current graph.
- SSE conversation-run stream emits redacted progress events, retrieval-route/answer-mode metadata, compact localized ko/en `agent_trace` steps, real ordinary-provider `answer_delta` chunks, and a final run response aggregated from those same chunks.
- Assistant-message replay now also supports an SSE stream path, so regeneration can show live progress and answer deltas while preserving the old transcript unless the replay completes successfully.
- Run summaries and run activity events are persisted and readable.
- Persisted activity events use a closed, `event_type`-discriminated OpenAPI union;
  every event payload and nested `agent_trace.evidence` object passes through a typed
  allowlist before leaving the API.
- Completed comprehensive-document runs expose refresh-safe `document_coverage` in run responses/details and a redacted `full_document_read` persisted/SSE event with document metadata, half-open character offsets, total length, and latency. Neither contract includes raw document text or the internal continuation cursor.
- Run, resume, and replay SSE keep `retrieval_completed` as a single progress event, but derive terminal citations, insufficiency, and coverage from the final graph retrieval state after the full-document response-node re-read. A TOCTOU change therefore fails closed with null coverage and no stale full-document evidence.
- Completed attributed runs expose the complete user-visible consulted evidence through nullable
  `consulted_sources` and the conservative answer-supported subset through `citations`. Both
  arrays reuse persisted evidence IDs. Legacy runs return `consulted_sources=null`; new runs use
  a list, including `[]` for a genuinely empty consulted set.
- Failure path records a failed run with redacted event metadata.
- Opt-in document-selection HITL emits V2 for new runs while retaining V1 waiting-checkpoint resume compatibility. Exact filenames resolve automatically; otherwise the backend exposes a ranked shortlist of at most five authorized documents, accepts two bounded human refinements on the same run, and opens broad browsing only after exhaustion. Product DB refresh refilters current authorization and preserves one original expiry across fresh per-attempt UUIDs.
- Document-selection options are a narrower user-control boundary than retrieval: personal/group documents may be chosen, while ambient system knowledge remains automatically injected, hidden from the option list, and invalid as a submitted resume selection.
- Conversation-run timing histograms cover sync and streaming outcomes for internal
  performance review when metrics are enabled.

### Knowledge/RAG prototype

- Knowledge-base create/list.
- Text document ingestion remains compatible.
- Upload path for PDF, Markdown, plain text, `.xlsx`, `.pptx`, and DOCX-only `.docx` with safe metadata persistence; PDFs keep page provenance, Office uploads keep Markdown parse artifacts where available, native-text PDF happy paths skip duplicate pypdf pre-classification after PyMuPDF passes the existing quality gate, and hosted ingestion can run through an external worker so heavy parser/embedding/indexing work no longer has to share the web request process.
- Deterministic chunks, provider-backed JSON embeddings (deterministic by default, OpenAI opt-in), entity mentions, and co-occurrence relationships.
- RAG Agent now owns the assistant-facing conversation-run retrieval boundary through `my_agents/agents/rag_agent/retrieval.py`; `general_assistant` invokes it inside the graph before memory/answer nodes only when the source-selection gate chooses private knowledge-base retrieval.
- The same RAG Agent runtime now owns typed `resolve_full_document_target` and `read_full_document_range` seams for explicit whole-document tasks. Resolution and every read reuse the permission-first user-selectable-document filter, including owner/group/explicit-document grants while excluding ambient system KB documents.
- For explicit comprehensive-document intent, normalized extracted text at or below 24,000 characters is one complete read. Larger documents currently contribute only characters `[0, 12000)` and receive a localized partial-review disclosure; overlapping authorized chunks remain the consulted provenance source.
- ContextForge remains the delegated permission-first retrieval engine behind that boundary, with a thin LangGraph RetrievalGraph wrapper over deterministic query planning, source-boundary handoff, independent vector and request-local `BM25Okapi` lexical rankings, `chunk_id`-keyed RRF fusion (`k=60`), default Jev rubric reranking with deterministic and lazily loaded cross-encoder alternatives, high-recall context packing, redacted retrieval evidence, and opt-in Rich debug traces for role handoff messages.
- Retrieval candidate gathering includes authorized document title/source-filename metadata matching, so filename-only user references can find the matching uploaded document even when the filename is absent from chunk content.
- Ingestion stores structured knowledge entities for API endpoints, config keys, shell commands, error codes, and database table references with document/chunk/run/page/offset provenance.
- Deterministic retrieval routing supports `no_retrieval`, `retrieval_required`, `retrieval_optional`, and `clarification_required`. Non-interrupted clarification replies retain visible text; checkpoint-backed HITL instead returns explicit `waiting_for_input` interaction state, not a completed assistant reply.
- Permission-aware retrieval filters candidate chunks before ranking/expansion/composition.
- Structured enumeration prompts such as “list API endpoints in this document” can retrieve by extracted entity type instead of relying only on vector/keyword wording overlap.
- Broad personal-document fallback now retrieves recent authorized chunks for resume/profile/uploaded-document questions when exact term matching returns nothing.
- Authorized retrieved context plus `answer_mode` is now produced by the RAG Agent call inside the general assistant graph; the `rag_agent` contract graph still verifies compact trace stages and grounding checks before citation-backed replies are persisted.
- System knowledge bases (`scope=system`) are manager-only for CRUD/document
  operations but ambiently included in authenticated chat retrieval, including guest
  sessions. Authorized answerable snippet text reaches the model; ambient system source
  identifiers and provenance remain internal rather than being included in provider context,
  while public run/event/citation responses omit system KB counts, IDs, filenames, snippets,
  and citations.
- ContextForge, retrieval phases, embedding provider calls, reranker calls, and
  graph invocation timings are recorded as opt-in internal Prometheus histograms.

### Persistence and migrations

- SQLAlchemy models cover auth, auth lifecycle tokens, sessions, groups, documents, knowledge artifacts, structured knowledge entities, conversations, runs, events, and citations.
- Alembic migrations cover the initial service schema, auth lifecycle, run detail refresh fields, PDF upload provenance fields, guest access state, retrieval-routing run metadata, pgvector chunk embeddings, async extraction-run progress fields, structured knowledge entities, the `users.user_type` privilege column, and nullable citation-attribution markers without legacy backfill.
- SQLite in-memory auto-create supports offline tests.
- Postgres/Neon readiness is documented, with external DB tests skipped unless configured.
- Hosted Render deployment uses Neon/Postgres and was verified through redacted runtime diagnostics.

### Documentation and learning support

- Bilingual root README pair: `README.ko.md`, `README.md`.
- General assistant README pair under `my_agents/agents/general_assistant/`.
- ContextForge README pair under `my_agents/agents/context_forge/`.
- RAG Agent workflow README pair under `my_agents/agents/rag_agent/`.
- Product architecture notes under `docs/product-chat-service/`, including the G001
  architecture report at
  `docs/product-chat-service/22-general-assistant-rag-agent-architecture-change-report.md`.
- Personal backend learning logs and my-agents-specific project notes under `docs/learning/`.
- Reusable LangGraph practice conventions, pattern docs, and runnable simulated-agent implementations now live in `~/Git/Playground/langgraph-playground`.

## Latest verification evidence

Private document files and preferences — 2026-10-18 (Active, implemented and verified locally; hosted rollout pending):

- Final complete backend suite after WAL, protected-span processing, and exact-source text
  packing: **1,172 passed, 42 skipped, 12 existing warnings** in 172.28 seconds. The affected
  ingestion module also passed all **35 checks**. Earlier database/ingestion/processing/auth
  checks passed: **129 passed, 1 skipped**. Skipped checks do not establish their gated runtime
  scenarios; the warnings are existing dependency/API deprecations.
- Earlier forced interleaving reproduced an in-memory SQLite `StaticPool` isolation failure:
  closing a polling session could roll back the worker's pending completion on the same connection.
  Threaded tests now use file SQLite; **24/24 repeats** passed without increasing their timeout.
- Real concurrent uploads then exposed rollback-journal blocking of an independent auth/session
  reader during a large atomic index write. File SQLite now enables and verifies WAL, retains
  `FULL` synchronization and the five-second busy timeout, and still permits only one writer.
  A regression spills more than 5 MiB and verifies the reader sees old committed data before
  commit and new data afterward. PostgreSQL and in-memory behavior are unchanged by WAL setup.
- R2 private originals require PostgreSQL or SQLite on persistent local disk. In-memory Product
  DBs advertise direct uploads off and reject direct/registered multipart retention with 503
  before storage writes, preventing ownerless objects after an ephemeral database restart.
- Applied migration `20261018_0042` to the existing local PostgreSQL development database after
  confirming no active ingestion. Before/after digests preserved **13 documents and 1,136 chunks**.
  No hosted migration or automatic reprocessing was performed.
- Development R2 CORS was read back with exactly `http://localhost:3000` and
  `http://localhost:3100`, methods `PUT`, `GET`, `HEAD`, allowed `Content-Type`, exposed `ETag`
  and `Content-Disposition`, and 600-second preflight caching. Production/preview origins are
  not configured. A one-day expiry targets only `staging/`; the existing seven-day incomplete
  multipart-upload abort rule remains, with no original expiry. Backend staging cleanup waits
  for admission expiry plus two minutes; reserved/failed server writes get five minutes to settle.
- Bucket-scoped application credentials passed SDK `HeadBucket` (HTTP 200). The local endpoint's
  bucket suffix was removed so bucket and account endpoint are separate SDK inputs; account URLs
  and credentials remain local-only. Real R2 API round trip: **18/18 checks passed**, including
  auth/CSRF, OPTIONS 204/PUT, hash and download byte identity, UTF-8 Korean filename, denied unsigned
  GET, idempotent completion, standard ingestion, honest deterministic AI provenance, reprocess,
  deletion/download revocation, and provider erasure.
- Synthetic original and staging bytes were removed. Staging was manually removed after the test,
  with its durable expiry job left scheduled; this does not establish a real one-hour expiry wait.
- The first real OpenAI probe failed fidelity checks safely without DB mutation. After protecting
  code/table spans, a real `gpt-6-luna` probe preserved all four principles in a synthetic Korean
  state-design excerpt and kept indented Python byte-identical. Provenance was `openai`, two
  sections, with section-location and protected-content warnings. This checks one real processing
  boundary, not broad quality/latency or a complete production AI-ingestion workflow.
- Plain-text packing on the exact synthetic **4.8 MB Korean fixture** reduced index chunks from
  **200,000 to 1,334**, with a maximum of 1,499 characters and full source-span coverage.
  Chunking CPU time was **0.231 s before / 0.300 s after**; this demonstrates fewer embedding/index
  rows, not a 150-fold CPU speedup. Spreadsheet/presentation record boundaries stay isolated.
- Real concurrent API/R2 ingestion of the 4.8 MB fixture and a 31-byte file completed in **6.03 s**
  with WAL verified, both hashes matching, and no API errors. This is one local synthetic case,
  not a hosted throughput or latency guarantee.
- Final real browser walkthrough passed in **14.5 s**: preferences persisted, small Markdown and
  4.8 MB text uploaded concurrently, original download hash and provenance matched, and both
  documents were removed with HTTP 204. No 5xx responses, page errors, or cookies/CSRF headers
  sent to R2 were observed. The earlier real BFF + R2 suite passed **22/22**.
- Final frontend checks: **493 unit tests passed**, **11 original-file scenarios passed**, and
  the full browser suite reported **256 passed, 2 skipped, 1 known baseline failure** at
  `conversation-list.spec.ts:188`. TypeScript, Biome (317 files), and build passed. These checks
  include safe error copy and same-upload-ID completion retries in the separate repository.
  No hosted migration, production enablement, or deployment is claimed.
- [Current contract](./product-chat-service/44-private-document-files-and-preferences.md) and
  [debugging lessons](./learning/project-notes/private-originals-and-atomic-document-processing.md).

Document-answer reliability — 2026-10-18 (implemented and verified locally; not deployed):

- Full offline suite: **963 passed, 40 skipped, 12 existing dependency/API deprecation warnings**
  in 140.22 seconds. Final focused reranker/fallback checks: **51 passed**; Ruff lint/format and
  diff whitespace checks passed. PostgreSQL identity/migration checks: **25 passed** against an isolated local
  PostgreSQL 17/pgvector container, including the real vector-distance path and model metadata parity.
- English/Korean/code tail-evidence baseline: **0/3** facts reached the old Jev prefix; **3/3** reach
  the new query-bearing window under the unchanged byte cap. Scoring is mocked, not live quality
  evidence. Selector-only means over 100 iterations: **0.95 / 0.41 / 0.62 ms** respectively.
- Migration `20261017_0041` preserves old vectors as unknown; explicit re-ingestion is required
  for their semantic lane. New chunk and metadata-profile vectors receive complete index identity.
  Keyword/BM25 and authorization boundaries remain intact. No automatic paid backfill ran.
- Optional cross-encoder windows and final ordinary/workspace text budgets are model-aware;
  unknown tokenizer mappings/cache misses use an explicit conservative fallback. Tests include
  final disclosure accounting, query/window limits, invalid vectors, and permission isolation.
- Generated OpenAPI is byte-identical to the baseline (SHA-256
  `976ba5b29a28d4b60a3b79fb38694689fe177f158e2c1ef204fb49ac0b1e1cc2`). No frontend model or UI
  changes are needed. No dependencies, workers, or hosted services were added.
- Applied migration `0041` to the existing **local** PostgreSQL development database after
  confirming no active runs. Digest checks preserved all **1,136 chunk vectors and 11 metadata-profile
  vectors**. They remain unknown until explicit re-ingestion; no hosted migration or backfill ran.
- [Current contract](./product-chat-service/43-document-answer-reliability.md) and
  [learning evidence](./learning/project-notes/tokenizer-consistency-audit-and-rag-index-safety.md).


Recoverable answer generation — 2026-10-17 (local implementation; hosted rollout pending):

Final policy: `MY_AGENTS_DURABLE_RUNS_ENABLED=false` by default. The owner keeps the existing
single-service Render deployment; a hosted worker is not provisioned. Disabled new requests use
legacy execution; enabled requests require a ready independent worker. Existing durable run
recovery uses its own execution mode. Local testing can enable the flag independently of Render.

- Full offline backend suite: **928 passed, 37 skipped, 12 dependency/API deprecation warnings**
  in 159.55 seconds after restoring default-off operation; Ruff lint/format and diff whitespace
  checks passed. The 37 skips include 23 optional PostgreSQL durability cases plus existing gates.
  Focused health/admission checks: **37 passed, 23 optional PostgreSQL skips**. Disabled mode
  blocks fresh async admission despite worker heartbeat, preserves idempotent receipts and
  saved output subscriptions, and keeps legacy generation available. The running local API
  reported `enabled: false, ready: false` during that check. Pre-commit focused validation
  passed **52 tests, 23 optional PostgreSQL skips**; lint, format, and diff checks remained clean.
- Final opt-in frontend verification: **465/465 unit tests**, Biome (310 files, no warnings),
  typecheck, and build (20 routes) passed. Browser suite: **245 passed, 2 skipped, 1 known failure**
  (`conversation-list.spec.ts:188`), including **12/12 durable/gate cases**. Flag-on real-BFF
  smoke passed **22/22**. Final real-browser login/send/reload restored the session and rejoined
  mid-answer from saved output: one answer, no re-admission, no page errors. Temporary test
  API/worker and frontend server were stopped after verification. The owner subsequently verified
  local opt-in operation, then requested stopping the local worker; local environment values are
  separate from the default-off hosted policy.
  The legacy fixture adapter and its two changed spec assertions were
  removed, so ordinary browser fixtures exercise legacy execution again.
- A disabled standalone worker exits with a configuration error before DB initialization.
  Optional VS Code worker/API launch profiles retain matching environment overrides.
- Local startup follow-up: the owner's API used the VS Code PostgreSQL profile while no worker
  was attached to that database. Migration `20261017_0040` was present. Starting a worker with
  identical profile overrides changed port 8000 health from not ready to ready. Added matching
  API/worker VS Code compounds; JSON/profile checks passed. This local worker was subsequently stopped when the owner restored default-off operation; no hosted worker or real-model answer validation is claimed by this startup check.
- Earlier targeted storage/migration/API suite: **53 passed** across SQLite and an isolated local
  PostgreSQL 17/pgvector container. Per-test schemas were isolated and removed. Fresh migrations
  through `20261017_0040` succeeded on both databases; downgrade rejects active/waiting durable
  work. A further two migration tests passed after strengthening the waiting-run rollback guard.
- Verified atomic repeated admission, current-status receipts, cursor replay/pruning, terminal
  reconciliation, subscriber detachment versus explicit Stop, concurrent Stop/finalization,
  lost ownership, expired waits, rapid resume before previous-worker cleanup, permission/session
  revocation, guest boundaries, mocked workspace artifacts, regeneration, and erasure.
- Final focused replay/terminal checks: **8 passed** across SQLite/PostgreSQL, plus **16 legacy
  replay tests passed**. Durable regeneration now prunes history in the completion transaction;
  rollback preserves old history, later admissions survive, and late serialization failure cannot
  emit a false failure for a canonically completed answer.
- Locally served OpenAPI verified additive normal/resume/replay admission, snapshots, and GET subscriptions
  with delivery IDs and route-specific SSE schemas. All schema references resolve. The run list
  and waiting detail identify `execution_mode` independently of worker readiness.
- Opus reported **22/22 real-BFF checks passed** against the final isolated deterministic backend.
  Both agents verified UI login and session/answer restoration on reload; local DB evidence showed
  exactly one run and assistant message. Mocked browser checks cover partial-output reconnect.
  The initial session-restore hang was a dev bind-hostname/browser-origin mismatch, resolved by
  matching `localhost`; it required no application or security-policy change.
- Final frontend report from Opus: **463/463 unit tests**, Biome/typecheck/build passed;
  full browser suite **239 passed, 2 skipped, 1 pre-existing failure** at
  `e2e/conversation-list.spec.ts:188`. The intermittent transcript-autoscroll case passed.
  All **6 durable browser scenarios** passed. Node 26 DEP0205 warnings remain.
- Opus also verified real browser reload during an answer: session restored, snapshot fetched,
  subscription continued after cursor 2, one saved answer, no re-admission and no page errors.
  Codex independently verified browser login/send/reload and the one-run/one-answer DB invariant.
- Separate existing frontend issue: BFF query filtering still drops interaction-options pagination
  cursors outside the new durable-stream route. Opus recorded it as separate scope; it is not
  silently claimed fixed by durable-run delivery.
- Temporary local API/answer-worker and frontend test processes were stopped after verification;
  the owner's existing development processes on ports 8000/3000 were left running.
  Disposable PostgreSQL schemas/container were removed. Hosted rollout remains pending.
- Automated checks used deterministic/mocked providers. No hosted schema migration, worker
  deployment or production enablement is claimed. [Runtime guide](./product-chat-service/42-durable-answer-generation.md).

Backlog reconciliation — 2026-10-17:

- Refreshed remote refs and verified heads with `git ls-remote`: `main` is `3b6fd23`,
  `develop` was `1f654c5`, with divergence `0 / 1`, before this documentation update.
- Confirmed `6073312` (GPT-5.6 normalization), `2f2e836` (GPT-6 compatibility), and
  `1e18c8d` (bounded Jev decisions) are ancestors of remote `main`.
- Historical implementation checks below retain their original dates and limitations; old
  publication-pending labels do not override this branch reconciliation. Live model/provider
  matrices and operational checks remain separate from repository integration.
- Current local validation: `uv run pytest -q` reported **890 passed, 14 skipped, 12 warnings**
  in 131.34 seconds. Ruff lint/format passed (294 files); diff whitespace, 94 local link targets,
  22 heading anchors, and the changed-document credential/personal-email scan passed. Warnings are
  existing SWIG, HTTP status constant, and LangGraph/asyncio deprecations. Skipped tests do not
  establish PostgreSQL/live-provider verification.
- Hosted browser smoke passed: authenticated session, 425-byte Markdown upload/ingestion,
  four correct fixture facts, supporting-source marker, and answer/citation restoration after
  full reload. One unrelated retrieved reference remains a quality observation, not a blocking
  frontend finding. [Evidence](./product-chat-service/41-production-smoke-evidence-2026-10-17.md).

Message-to-answer walkthrough — 2026-10-02 (**Completed:** owner-approved documentation):

- Added adjacent English/Korean service-flow documents with nine Mermaid views across six types covering
  admission, streaming, continuity, graph branches, RAG/Jev reranking, workspace recall,
  selection/resume, and terminal states. Source links distinguish execution from public evidence.
- All nine diagram designs were visually inspected and all 31 official Mermaid types assessed.
  After the owner-approved language edits, both language versions render successfully with
  Mermaid CLI 11.16.0 (18 diagrams total). Each language has its own SVG fallback set.
  Local file links and credential-pattern checks passed; the review preview remains a local artifact.
- Full offline suite: **826 passed, 14 skipped, 12 dependency deprecation warnings**;
  Ruff lint/format and diff checks passed. Relative file links checked; no live provider or
  frontend runtime validation is claimed. Runtime behavior is unchanged.
- [Walkthrough](./product-chat-service/38-message-to-answer-service-flow.md).


Markdown language naming — 2026-10-02 (**Completed:** applied on develop):

- English is the default `.md`; Korean uses `.ko.md`, colocated in each topic folder.
  Migrated 94 Markdown paths and an unchanged companion OpenAPI JSON, removed four language-only
  folders, and merged the product
  landing router into its English reading index. Root/agent README defaults are now English.
- Seven Korean-only learning notes retain their original content under `.ko.md`; no translations
  were invented. Instructions, repo-owned skill references, and navigation follow the convention.
- `scripts.learning_log` defaults to English and supports explicit `--language ko`; both languages
  share reading-order numbering. All 458 local Markdown links resolve. Full offline suite: **827 passed / 13 skipped**,
  with 12 existing dependency/API deprecation warnings; Ruff lint/format and diff checks pass. Old external bookmarks and historical frontend references
  require the new paths after publication.
- [Naming authority](./README.md#language-and-filenames).


Jev evidence reranking — 2026-10-02 (**Shipped:** implemented on develop):

- Default `MY_AGENTS_RERANKER_MODE=jev`; deterministic and cross-encoder remain alternatives.
  Routing-provider selection is independent. Offline response mode suppresses default Jev calls.
- Local-only, opted-in console comparison shows before/after ranks, document/chunk locations,
  fused/rerank scores, and bounded excerpts; preview/production suppress this table.
- Fixed-rubric scoring sends only the query, synthetic IDs, and bounded authorized excerpts.
  Any failed batch restores the complete fused shortlist; original retrieval scores remain intact.
- Full offline suite: **826 passed / 13 skipped / 12 dependency/API deprecation warnings**.
  Ruff lint/format and diff whitespace checks passed. No dependencies, migrations, frontend
  contract changes. Live component benchmark: 54 scored runs over six frozen authorized cases;
  mean nDCG@5 deterministic 0.595 / Jev 0.964 / warm BGE 0.657. Packed fact coverage
  75.0% / 100.0% / 91.7%; median scoring 0.018 / 1518.340 / 2557.392 ms.
  Jev scoring API-reported cost: $0.010742886 for 18 passes. No final-answer quality judgment.
  Broader held-out queries, production rollout/load, and truncation stress remain unverified.
- [Benchmark protocol, redacted evidence, and verdict](./performance/reranking-benchmark-2026-10-02.md).
- [Current reranking contract](./product-chat-service/37-jev-evidence-reranking.md).

Static workspace image inputs — 2026-09-30 (`develop` implementation):

- Backend **765 passed / 13 skipped / 12 dependency/API deprecation warnings**; Ruff lint/format
  and diff checks passed. Frontend **399 unit / 18 workspace browser checks** passed, with the
  pre-existing file-drop failure documented. OpenAPI/real-BFF refusal and guest checks passed.
- The owner reported successful manual browser testing; agent live cloud image execution and
  the complete format/model/provider matrix remain unverified.
- [Durable completion evidence](./completed/workspace-image-inputs.md).


Assistant model preferences and compatibility — 2026-09-30 (`develop` implementation;
production rollout and live provider access pending):

- Backend **747 passed / 13 skipped / 11 dependency deprecation warnings**; Ruff lint/format
  and diff checks passed. Frontend **390 unit / 21 targeted browser tests** passed, plus
  lint/typecheck/build; authenticated deterministic BFF and OpenAPI comparison passed.
- Exposed choices are GPT-6.1 Sol, GPT-6 Luna, and GPT-6 Astra; all six API-supported
  selections/defaults remain valid. Apply migration `20260930_0035` before existing-DB rollout.
- Two frontend browser failures reproduce on clean develop; live provider/production checks
  remain separate. [Durable completion evidence](./completed/assistant-model-preferences.md).


GPT-5.6 normalization and frozen effort contract — 2026-09-27 (historical implementation evidence;
integration on both remote branches verified 2026-10-17):

- Direct GPT-5.6 Sol smoke accepted none and rejected minimal with HTTP 400. The shared
  normalizer now maps minimal to low for GPT-5.6 as well as GPT-6 before persistence and
  provider requests. Public effort choices and their order are frozen; future models must
  adapt the normalization layer instead of changing client enums.
- Full offline suite: **643 passed, 14 skipped, 11 dependency deprecation warnings**.
  Ruff lint/format and diff checks passed. No new DB migration, dependency, or env setting.
- Canonical policy: [frozen effort contract](./product-chat-service/26-run-reasoning-preferences.md#frozen-public-effort-contract).


Warmer assistant defaults — 2026-09-23 (develop implementation; deployment not verified):

- Replaced repeated brevity instructions with warm, adaptive explanation guidance and
  set the default OpenAI verbosity to medium. Existing env overrides and token budgets remain.
- Full offline suite: **624 passed, 14 skipped, 11 dependency deprecation warnings**.
  Ruff lint/format and diff checks passed. Effective Responses `text.verbosity=medium` was
  verified offline; live tone/detail quality still needs comparison with representative prompts.
- User-configurable style is a separate [proposal](./idea/assistant-behavior-preferences.md),
  not an implemented preference API or frontend control.


Configured chat model identity — 2026-09-23 (develop implementation; deployment not verified):

- The ordinary chat system prompt interpolates the configured model ID from the same settings
  as API requests and explicitly permits disclosing that ID when the user asks.
- Full offline suite: **624 passed, 14 skipped, 11 dependency deprecation warnings**.
  Final disclosure wording additionally passed **26 responder tests**; Ruff lint/format passed.
  Provider-resolved snapshots and live answer behavior were not verified.


GPT-6 reasoning compatibility — 2026-09-23 (historical implementation evidence;
integration on both remote branches verified 2026-10-17; live provider matrix remains unverified):

- GPT-6 Pro is accepted; minimal becomes low before run persistence and provider calls.
  Chat/workspace, replay, guest defaults, capability reporting, and GPT-5.6 compatibility
  are covered. Active model defaults are unchanged.
- Full offline suite: **622 passed, 14 skipped, 11 dependency deprecation warnings**.
  Ruff lint/format and diff whitespace checks passed. No live GPT-6 request was made.
- [Compatibility learning note](./learning/project-notes/gpt6-reasoning-compatibility.ko.md).


Jev decision integration — 2026-09-23 (historical implementation evidence;
integration on both remote branches verified 2026-10-17; live decision evaluation remains open):

- Implemented source gate, RAG operation choice, and ContextForge intent via a shared
  `typesafe/jev-1.13` Decisions API adapter. OpenAI answer/metadata generation is unchanged.
- Missing keys, invalid output, and provider failures use deterministic rules; offline mode
  disables calls. `MY_AGENTS_DECISION_PROVIDER=openai` restores the prior decision providers.
- Full offline suite: **602 passed, 14 skipped, 11 dependency deprecation warnings**.
  After final text-block and nullable-summary changes: **33 focused tests passed**.
  Ruff check and format passed; no dependencies added. Jev live accuracy/cost/latency unverified.
- See [bounded decision learning note](./learning/project-notes/jev-bounded-decisions.ko.md).


LangGraph stale-connection hotfix on 2026-09-05:

- Production chat exposed a failed initial checkpoint read after an SSL connection closed.
  The shared Psycopg pool now checks connections at checkout; it does not replay graph work.
- Before the fix, local server-side disconnection failed both checkpoint and Store reads.
  After the fix, all **4 PostgreSQL persistence tests passed**, including restart/resume.
- Full offline suite: **585 passed, 14 gated skips, 11 warnings**; Ruff lint/format passed.
  No schema, dependency, or environment changes. Hotfix `e62d45a` was pushed to main and
  fast-forwarded into develop; both remote branches were verified at that commit.
- The owner reported successful authenticated chat after the hotfix. This confirms immediate
  recovery, not the longer-idle production case; that remains unverified. Health/401 probes
  do not exercise checkpoint reads and are not evidence that this failure path is fixed.
- [Debugging note and recovery boundaries](./learning/project-notes/langgraph-stale-connections.ko.md).
- The owner confirmed Render's pre-deploy command is Alembic-only. The stronger framework
  setup/status/reconciliation chain and isolated regression release gate are documented
  recommendations, not configured automation. See [the Render runbook](./product-chat-service/14-render-migration-and-rollback-notes.md#production-pre-deploy-guardrail).

True checkpoint-resume streaming on 2026-08-26:

- Reproduced the UX regression in source: `/resume/stream` executed the synchronous checkpoint
  resume to completion before its first SSE yield, then split the finished reply into artificial
  deltas. It emitted no live `run_resumed`, retrieval, or graph progress.
- Sync and SSE resume now share one authorization/atomic-claim helper. SSE emits `run_resumed`
  first and drives the checkpoint with LangGraph `messages` plus `updates`, with real progress,
  real provider deltas when available, and cancellation checks between stream steps.
- The regression test failed before the fix because `answer_delta` was the first event. It now
  requires `run_resumed` first and both `retrieval_completed` and `graph_invoked` before the first
  answer delta.
- The final backend suite passed: **534 passed, 2 skipped, 11 warnings** in 56.36s. Ruff lint,
  Ruff format-check, and `git diff --check` passed.

Consulted-source and answer-supported citation split on 2026-08-25:

- Added nullable `ConversationRunResponse.consulted_sources` as the complete user-visible
  consulted superset while `citations` is now the conservative post-hoc answer-supported subset.
  Overlapping entries reuse the same persisted evidence row and therefore the same `id` and
  `chunk_id`.
- Added nullable Product DB attribution markers without legacy backfill. Legacy runs serialize
  `consulted_sources=null`; attributed runs serialize a list, including `[]` for a genuinely
  empty set. Sync, normal SSE, resume SSE, replay, and run-detail refresh share the serializer.
- Generated OpenAPI declares `consulted_sources` as nullable array items referencing
  `CitationResponse`; the exact contract is covered by `tests/test_kb_openapi_contract.py`.
- `CitationResponse` also exposes nullable `document_title` and `knowledge_base_name` so the
  product UI can collapse chunk rows into one human-readable entry per document, optionally
  aggregating pages while hiding internal IDs and snippets.
- The final offline suite passed: **534 passed, 2 skipped, 11 warnings** in 53.41s. Ruff lint,
  Ruff format-check, and `git diff --check` passed on the final tree.

Many-chunk full-document provenance fix on 2026-08-25:

- Reproduced the reported local document as an authorized, completed 16,600-character Markdown extraction with 190 valid current chunks. The former 100-chunk safety cutoff converted that valid provenance into zero chunks and triggered insufficient evidence after document selection.
- Full-document reads now validate at most 2,000 overlapping chunks and retain at most 100 evenly distributed provenance chunks, including the first and last. The exact local document now reports complete coverage with 100 unique consulted-source records spanning ordinals 0 through 189.
- Added a 190-section Markdown service/API regression and deterministic coverage for the exact Korean `문서를 모두 읽고 내용을 요약해줘` intent. A credential-free graph invocation against the local document selected `read_authorized_document_comprehensively`, returned `document_grounded`/`complete`, produced 100 consulted-source records, and did not return the insufficient-evidence fallback.
- The pre-attribution full-document suite passed: **528 passed, 2 skipped, 11 warnings** in 54.28s. Ruff lint, Ruff format-check, and `git diff --check` passed on that tree.

Full-document retrieval vertical-slice implementation on 2026-08-24:

- Added Luna and deterministic Korean/English semantic-intent fixtures, complete/partial range behavior, permission and exact-target replay checks, ambiguous document-selection resume, refresh-safe coverage, SSE disclosure, citation-range checks, and a checkpoint raw-body regression.
- Added fixed Luna standard/low model-policy, strict required tool binding, natural Korean regression, focused negative controls, invalid-output fallback, provider-timeout fallback, and false-positive prevention in `tests/test_rag_agent_tool_selection.py`.
- `uv run pytest -q tests/test_rag_agent_tool_selection.py tests/test_rag_agent_contracts.py tests/test_graph.py tests/test_full_document_retrieval.py tests/test_retrieval_gate.py tests/test_langgraph_persistence.py tests/test_agent_event_contract.py` passed: **57 passed, 1 skipped, 5 warnings** in 2.42s.
- One credentialed Luna smoke selected `read_authorized_document_comprehensively` for the original natural Korean prompt without reading document content during planning.
- The final reconciled offline suite passed after moving all comprehensive intent ownership out of `classify_request`: **525 passed, 3 skipped, 11 warnings** in 82.10s. Ruff lint, Ruff format-check, and `git diff --check` also passed on the final tree.

Guest policy and email delivery verification on 2026-08-09:

- The automatic-approval request path, using the production Resend credential and
  verified `my-agents.dev` sender against Resend's `delivered@resend.dev` test
  recipient, returned `200 accepted`; Resend reported the message as `delivered`.
- A separate request through the production Vercel BFF returned `200 accepted`, but
  produced no matching Resend event. The checked production config snapshot also has
  `MY_AGENTS_GUEST_CODE_AUTO_APPROVAL=false`, so hosted automatic delivery was not
  active at verification time. Enable the flag in the hosted service and redeploy or
  restart before the frontend promises immediate code delivery.
- The production BFF currently rejects `GET /auth/guest/policy` as a path outside its
  allowlist; add the path when the backend contract is deployed.

Frontend contract hardening on 2026-08-09:

```text
uv run pytest -q
474 passed, 2 skipped, 9 warnings in 70.70s

uv run ruff check . --no-cache
All checks passed!

uv run ruff format --check .
218 files already formatted

git diff --check
passed
```

Internal timing metrics implementation on 2026-06-16:

```text
uv run pytest -q tests/test_metrics.py tests/test_settings.py
35 passed, 5 warnings in 3.01s

uv run pytest -q tests/test_metrics.py tests/test_settings.py tests/test_agent_observability_evals.py tests/test_context_forge_contracts.py tests/test_context_forge_reranking.py tests/test_permission_aware_rag.py tests/test_conversations_api.py
108 passed, 5 warnings in 13.46s

uv run ruff check . --no-cache
All checks passed!

uv run ruff format --check .
201 files already formatted

uv run pytest -q
415 passed, 1 skipped, 9 warnings in 47.00s

git diff --check
passed
```

Product status docs refresh on 2026-06-14:

```text
uv run pytest -q
371 passed, 2 skipped, 9 warnings in 38.29s

uv run ruff check . --no-cache
All checks passed

uv run ruff format --check .
189 files already formatted

git diff --check
passed
```

Memory architecture / ContextForge graph review follow-up on 2026-06-10:

```text
uv run pytest -q tests/test_graph.py tests/test_conversations_api.py tests/test_context_forge_contracts.py tests/test_context_forge_reranking.py tests/test_context_forge_structured_retrieval.py tests/test_permission_aware_rag.py tests/test_rag_agent_contracts.py
85 passed, 5 warnings

uv run pytest -q
349 passed, 1 skipped, 9 warnings

uv run ruff format --check .
183 files already formatted

uv run ruff check . --no-cache
All checks passed

git diff --check
passed
```

Review follow-up on 2026-06-10: graph-owned memory recall now preserves internal redacted memory-source audit snapshots for failed runs when recall completed before a later provider failure, while frontend-visible run events expose only memory counts/categories/provenance types. Documentation now states that ContextForge `RetrievalGraph` is already a thin runtime wrapper and must not be checkpointer-persisted as raw retrieval state.

Previous full local verification run: 2026-05-30

```text
uv run pytest -q
278 passed, 2 skipped, 7 warnings in 31.53s

uv run ruff check . --no-cache
All checks passed!

uv run ruff format --check .
173 files already formatted

git diff --check
passed
```

Additional docs/status-review checks on 2026-05-30:

```text
MY_AGENTS_ENV_FILE= MY_AGENTS_RESPONSE_MODE=deterministic uv run python - <<'PY'
from fastapi.testclient import TestClient
from my_agents.api import create_app
client = TestClient(create_app())
print(client.get("/health").status_code)
print(client.post("/assistant/chat", json={"message":"Plan my next backend milestone","history":[]}).status_code)
PY
# health 200; assistant chat 200

git grep -n -I -E 'sk-[A-Za-z0-9_-]{20,}|postgres(ql)?://[^[:space:]]+:[^[:space:]@]+@|RESEND_API_KEY=.*re_|OPENAI_API_KEY=sk-|BEGIN (RSA|OPENSSH|PRIVATE) KEY' -- . ':!uv.lock'
# only safe placeholder examples in tracked docs/env examples
```

The test harness sets `MY_AGENTS_ENV_FILE=` so a developer's local `.env` file cannot leak file-backed SQLite, cookie, or provider settings into offline verification.

Agentic RAG workflow evidence on 2026-06-06:

- Added `my_agents/agents/rag_agent/` as the RAG Agent contract/verifier layer for the V1 agentic RAG workflow. It now includes a bounded Luna retrieval-tool selector while keeping deterministic trace verification and offline fallback. The public retrieval boundary is RAG Agent, ContextForge remains the internal focused-retrieval implementation, and authorization/execution/final-response work stays in its existing service boundaries.
- Conversation run responses, persisted events, and SSE payloads now expose compact localized ko/en `agent_trace` steps while preserving existing citation/evidence UI fields and avoiding raw prompt/snippet/provider-error leakage.
- Local verification: `uv run ruff check my_agents/api/conversations/agent_trace.py my_agents/api/conversations/run_events.py my_agents/api/conversations/run_lifecycle.py my_agents/api/conversations/serializers.py my_agents/api/conversations/endpoints/stream.py my_agents/conversations/schemas.py my_agents/agents/rag_agent tests/test_rag_agent_contracts.py tests/test_conversations_api.py` passed; `uv run pytest -q tests/test_rag_agent_contracts.py tests/test_context_forge_contracts.py tests/test_conversations_api.py::test_conversation_run_uses_server_owned_history tests/test_conversations_api.py::test_streaming_conversation_run_emits_events_and_persists_result tests/test_conversations_api.py::test_streaming_ambiguous_document_scope_emits_human_clarification_state` passed.
- Hosted smoke was not run for this worker slice; production smoke status remains the separate entry below.

Hosted smoke status on 2026-06-06:

- Production guest smoke passed through the Vercel production BFF and hosted backend after Render
  and Neon were upgraded from the prior constrained tier. Evidence is recorded in
  `docs/product-chat-service/16-production-smoke-evidence-2026-06-06.md`.
- Verified health, guest request, operator-issued guest code with Resend HTTP delivery, guest login,
  BFF session/CSRF cookie handoff, `/auth/me` guest restore, guest conversation-limit rejection,
  personal KB creation, text-document creation, ingest, selected-KB streamed run, answer deltas,
  one citation, persisted run detail citations, and run events.
- The guest `/auth/me` response intentionally returns `email=null`; guest identity is explicit via
  `is_guest=true` and `guest_expires_at`.
- Owner manual follow-up confirmed actual Resend guest-code inbox receipt and non-guest signup ->
  email verification -> login smoke.

Agentic RAG workflow v1 verification-lane status on 2026-06-06:

- Redaction requirements and the final evidence checklist are documented in
  `docs/product-chat-service/17-agentic-rag-v1-verification-plan.md`.
- `scripts.local_demo_smoke.assert_redacted_run_events` now fails if run event payloads expose
  sensitive keys such as `token`, `password`, `api_key`, `raw_context`, `prompt`, `message`,
  `content`, or `reply`, and the smoke path checks for prompt/account/document strings in run
  events.
- `tests/test_local_demo_smoke.py` covers safe redacted payloads, raw prompt leakage, forbidden
  nested payload keys, and malformed event payloads.
- Full integration evidence is still pending the active backend orchestration and frontend trace
  worker lanes; do not treat this docs/test lane as proof that the integrated agentic RAG v1 story
  is complete.

Earlier hosted smoke status on 2026-06-03:

- Local backend precheck passed with a temporary SQLite database and the backend-only smoke helper:
  `scripts.local_demo_smoke` completed health, auth/session, knowledge-base/document ingestion,
  streamed answer deltas, citations, and events.
- Hosted production had partial positive evidence before infra instability: signup email delivery,
  email verification, login, session restore, knowledge-base creation, document creation, and
  async ingestion enqueue were each observed working through the Vercel production frontend and
  Render backend.
- The full hosted E2E was not completed. The latest rerun reached `GET /api/my-agents/health`
  successfully, created a disposable mailbox, then blocked at hosted signup: one request timed out,
  retry returned Vercel/Render `502`, and a follow-up `GET /api/my-agents/health` also returned
  `502`.
- Current decision: do not add app-level keepalive, warmer, or periodic ping logic. Hosted-demo
  reliability should be solved by deployment tier/configuration when the plan is upgraded, not by
  code that exists only to wake Render or Neon.

## Known gaps / not complete yet

### Product/account lifecycle

The guest/operator implementations are listed in the [shipped index](#shipped-and-completed-index).
Remaining verification: guest-model pinning in live runs, PostgreSQL concurrency/proxy behavior,
cleanup enablement/execution, and registration-alert inbox delivery. The public policy endpoint
now advertises one trial per email and active-trial re-login; that alone does not prove enforcement.
Interactive reset is on `develop` only as of the 2026-10-17 remote check.

- Hosted auth email delivery is implemented through Resend HTTP from the verified `my-agents.dev` sender, with generic SMTP still available as a portable alternate transport. Provider secrets remain environment-owned and are not documented in the repo.
- Auth abuse protection is local/in-process by explicit Phase 1 decision; it is acceptable only for single-process public demos and is not a shared Redis/gateway limiter for multi-worker public deployment.
- No self-service or registered-account deletion surface; automatic guest cleanup is tracked above.
- Guest mode is implemented only as an env-gated public-demo path; no durable anonymous daily quota, self-service account deletion, or profile-management surface yet.

### Security and production hardening

- Needs explicit production security review.
- Needs shared/distributed rate limits before multi-worker public deployment; Phase 1 documents and tests the current single-process boundary.
- Credentialed CORS has explicit-origin configuration, but deployed frontend origins still need environment-specific verification.
- Needs secure cookie behavior verified behind the intended deployment/proxy setup.
- Hosted provider/host baseline exists for Render, Vercel, Neon, and Resend HTTP. The remaining smoke gap is the full post-deploy product path: document upload/ingest plus one cited chat answer after each deployment.

### Knowledge ingestion and retrieval

- Text-based upload and extraction supports PDFs through the current local parser chain (`pymupdf_text_v1` primary, then lazy pypdf classification for fallback routing to `pypdf_text_v2`, Docling Markdown, constrained Tesseract OCR, and deterministic stream fallback), Markdown through `utf8_markdown_v1`, plain text through `utf8_text_v1`, and Office uploads through local Markdown parsers (`openpyxl_markdown_v1`, `python_pptx_markdown_v1`, and DOCX-only `docling_docx_markdown_v1`).
- Original retention is an [active local implementation](#active-private-document-files-and-preferences) through optional private R2 storage. Historical uploads retain only extracted text, source metadata, and supported parse artifacts; their original bytes cannot be reconstructed and require re-upload. Final verification and hosted rollout remain open.
- Scanned/image-heavy PDFs have only a constrained local OCR fallback; legacy `.doc`, HTML, CSV/JSON structural parsing, PDF parse-artifact migration and production layout-aware parsing remain future work; private source-file retention is tracked in the active storage milestone.
- Async ingestion progress is available through an additive endpoint (`POST /documents/{id}/ingest/async`) plus direct run polling. Local/default mode still supports in-process threads; hosted mode can set `MY_AGENTS_INGESTION_EXECUTION_MODE=external_worker` and run `python -m my_agents.ingestion_worker`. Frontend multi-file upload fan-out is exposed as a safe `/health` hint backed by `MY_AGENTS_DOCUMENT_UPLOAD_CONCURRENCY` (default `3`). Durable queue semantics and stale-run recovery remain future work.
- Ingestion performance now has a repeatable local benchmark harness plus an opt-in redacted Rich timing panel (`MY_AGENTS_DEBUG_INGESTION_TIMING_LOGGING=true`) for upload parse, PDF parser subphases, extraction/indexing phases, and OpenAI metadata/embedding spans. OpenAI metadata generation overlaps chunk embedding/indexing when metadata mode is OpenAI-backed.
- Embeddings use a provider boundary: deterministic 32-dimensional lexical-hash vectors by default, or opt-in OpenAI embeddings through `langchain-openai` when `MY_AGENTS_EMBEDDING_MODE=openai`; Postgres chunks also store a pgvector `embedding_vector` through Alembic migration `20260521_0007`.
- The 2026-10-17 hosted smoke returned correct fixture facts and a supporting-source marker, but also listed one unrelated retrieved PDF. Add this precision case to retrieval-quality fixtures; the smoke did not establish a frontend defect.
- Retrieval ranking is permission-first RAG Agent -> ContextForge orchestration over pgvector SQL vector search on Postgres, JSON cosine fallback for SQLite/tests, an independent request-local `BM25Okapi` lexical ranking, `chunk_id`-keyed Reciprocal Rank Fusion (`k=60`), entity expansion, structured entity retrieval, default Jev rubric reranking, deterministic/cross-encoder alternatives over bounded authorized candidates, and a narrow personal-document fallback. BM25 reads a lightweight authorized chunk projection, hydrates only lexical top-k models, and retains the `keyword_match` source label, so this default hybrid path needs no dedicated DB index or migration; safe corpus caching/full-text indexing, multilingual tokenization, ANN/vector index tuning, production reranker packaging, and retrieval-quality/latency evals remain future work.
- `rag_agent` is the assistant-facing retrieval-agent boundary. Conversation runs enter it from the `general_assistant` graph; the RAG Agent delegates internally to ContextForge’s thin LangGraph `RetrievalGraph`. The current `rag_agent` contract graph remains the compact trace/grounding verification surface. Hard authorization stays in `RetrievalService`/ContextForge internals.
- Entity extraction is deterministic regex/technical-term extraction, not production NLP/LLM extraction. Canonical entity creation is conflict-safe for concurrent async ingestion: names are pre-collected in stable order and inserted with dialect-aware `ON CONFLICT DO NOTHING` to avoid Postgres unique-index lock cycles.

### Agent/product behavior

- [ ] **Proposed:** User-configurable friendliness, verbosity, and bounded explanation/format
  preferences. Define typed resolution, user persistence, replay, and final-answer-only scope
  before implementation. [Design proposal](./idea/assistant-behavior-preferences.md).

- Product conversation runs support SSE progress streaming and incremental `answer_delta` assistant text events. Ordinary OpenAI-backed answers call `ChatOpenAI.stream()`; deterministic fallback and comprehensive-document disclosure paths may still buffer by design.
- Dynamic model-authored reasoning summaries are implemented as a separate trust channel. Luna's
  bounded retrieval-planning explanation and Sol's provider summary are returned through nullable
  `reasoning_summaries`, streamed through `reasoning_summary_delta`, and reconstructed from
  persisted summary events. They remain separate from final answer text, verified trace, and
  evidence. See
  [`28-dynamic-reasoning-summary-contract.md`](./product-chat-service/28-dynamic-reasoning-summary-contract.md).
- Temporary conversation files are included in the deployed frontend `9c8e365`; feature enablement
  and end-to-end production verification remain separate. See [the completion record](./completed/document-workspace.md).
- Assistant Mermaid rendering is integrated and shipped in frontend `9c8e365`, with owner-reported
  implementation-time manual testing. Production feature-level and accessibility/stress evidence
  remain limited; see [the completion record](./completed/mermaid-rendering.md).
  AG-UI and A2UI remain future edge adapters and do not replace Product DB domain contracts.
- Legacy POST stream execution remains coupled to the HTTP/SSE request. The opt-in local durable-run implementation separates worker execution from delivery; migration, independent worker readiness, frontend integration, and hosted enablement remain separate gates. See [recoverable answer generation](#recoverable-answer-generation).
- Completed conversation runs can be refetched with persisted reply, route, and citations.
- `uv run python -m scripts.local_demo_seed` seeds a verified local demo user, text document, and extraction run for file-backed SQLite demos.
- `uv run python -m scripts.local_demo_smoke --base-url http://localhost:8000` verifies the seeded V1 API path without the frontend.
- Credentialed CORS can be enabled for exact frontend origins through `MY_AGENTS_CORS_ALLOWED_ORIGINS`.
- `docs/product-chat-service/10-frontend-demo-runbook.md` documents local SQLite demo startup, dev auth outbox, cookie/CSRF expectations, frontend SSE flow, and run-detail refresh.
- `docs/product-chat-service/11-v1-phase-0-contract-freeze-evidence-map.md` freezes the Phase 0 strict V1 DoD evidence matrix, backend OpenAPI inventory, frontend gate expectations, and known backend contract gaps by phase.
- `docs/product-chat-service/12-public-demo-deployment-readiness.md` defines hosted preview/public smoke gates, provider/dependency decision records, privacy boundaries, rollback paths, and redacted evidence bundle schema.
- Current production graph is still one assistant/controller path, now with a graph-owned RAG Agent retrieval node before memory/answer synthesis.
- Full-document retrieval is an explicit-intent-only first slice. Documents up to the configured 24,000-character threshold can be covered completely; larger documents stop after the first configured 12,000-character range and must disclose partial coverage. Automatic continuation, multi-range summary accumulation, and final whole-document synthesis are not implemented yet.
- The current safety limits are character based, not provider-tokenizer based. Final answer-context token usage, provider-reported usage, and quality/latency comparisons against focused chunk retrieval remain open work.
- The graph version is now `general-assistant-checkpoint-v2`. Waiting runs created under an older graph version cannot be resumed after this deployment; drain or cancel them before rollout, or allow the existing version-mismatch path to fail them safely with `run_graph_version_incompatible`.
- Most route labels are capability metadata and response paths, not separate production specialist agents.
- Bounded tool paths exist for hosted web search, RAG-owned focused/comprehensive selection,
  and the optional hosted document workspace. Arbitrary user-defined tool workflows remain future
  work; authorization and execution limits stay in backend services.
- Memory runtime migration is partially implemented. Recall orchestration runs inside `general_assistant`; PostgreSQL deployments provide PostgresStore semantic candidate search, and every candidate is revalidated through the SQLAlchemy/Product DB governance adapter before entering context. SQLite retains the Product DB relevance fallback. The separate `memory_graph` extraction/update workflow is still unimplemented.
- PostgreSQL deployments now treat run-scoped PostgresSaver and PostgresStore as baseline process-owned infrastructure. The per-user experimental setting controls memory consent and eligibility; HITL availability derives from PostgresSaver presence. Framework setup is an explicit deployment prerequisite, and neither persistence primitive replaces Product DB transcripts or audit records. SQLite keeps non-durable graph execution and Product DB memory recall fallbacks.
- Focused retrieval does not yet let a bounded sufficiency decision request same-document neighboring chunks around authorized anchors. This adaptive expansion is a separate milestone from explicit comprehensive-document review; backend authorization, ordinal/offset windows, round/token budgets, reranking/packing, and citation selectivity must remain deterministic and test-backed even when a model requests more context.

### Deployment/ops

- Basic hosted deployment and CI/CD are configured: Render deploys the backend from Git, Vercel deploys the frontend production branch, Neon provides hosted Postgres, and Resend HTTP sends auth lifecycle email from `my-agents.dev`.
- Hosted signup -> email send -> frontend verification route has been proven after adding frontend `/verify-email` and `/password-reset` landing pages.
- Ingestion now has a web/worker split option: the web process can queue extraction runs only, while a separate ingestion worker claims and processes queued runs.
- Permanent redacted `DEPLOY_DIAG` logs are available for hosted smoke checks and deployment debugging.
- Render's owner-confirmed pre-deploy command runs Alembic automatically. Framework setup,
  reconciliation, isolated regression gates, and authenticated smoke are separate responsibilities;
  the stronger chain remains a documented proposal. See [the Render runbook](./product-chat-service/14-render-migration-and-rollback-notes.md#production-pre-deploy-guardrail).
- Opt-in Prometheus text metrics now expose aggregate backend timing for internal
  review. Production dashboards, alerts, OpenTelemetry traces, token/cost metrics,
  and failure-rate metrics remain future work.
- Future observability goal: add Prometheus + Grafana for common backend operations
  metrics, then evaluate Langfuse vs LangSmith for LLM/provider traces, token/cost
  metrics, prompt/version tracking, and eval/retrieval-quality workflows.
- Future retrieval UX goal: define Fast / Balanced / Thorough response-quality profiles
  that tune candidate/vector limits, injected context, reranking/expansion, and optional
  retrieval depth against measured latency while preserving the current high-quality RAG
  behavior as the benchmark.
- Frontend integration lives in the separate frontend repository by design.

## Recent integrated work

The maintenance slices were integrated into develop/main and released through `7a450cc`;
the owner reported no problems during the combined test pass. The later pool hotfix `e62d45a`
and immediate chat recovery are recorded above. Scope and historical test evidence are preserved
in [the maintenance completion record](./completed/backend-maintenance.md).

## Recommended next workflow

### Recoverable answer generation

- [ ] **Active:** Recoverable answer generation is implemented locally behind a default-off feature switch
  to preserve the existing single-service deployment: migration `20261017_0040`, independent answer worker, atomic admission,
  committed output, cursor/snapshot recovery, explicit Stop, worker-loss handling, and async
  resume/regeneration. Per-run `execution_mode` prevents switching existing runs to a legacy path.
  [Runtime guide](./product-chat-service/42-durable-answer-generation.md);
  [design rationale](./plan/durable-answer-generation.md).
  Backend validation passed on SQLite/PostgreSQL, and Opus verified frontend unit/browser/build
  and real-BFF integration. The vulnerability patch remains the frontend baseline. No hosted release,
  migration of hosted data, worker deployment, or production enablement is claimed.

### Documentation reconciliation

Backlog reconciliation is validated: stale implementation/publication statuses and the retrieval
sequence are aligned with ROADMAP. The hosted smoke is recorded in the completed index below.
Frontend repository changes remain outside this task.

### Active: private document files and preferences

- [ ] **Active:** Private R2 originals, direct-upload admission/finalization, authorized downloads,
  standard/AI-assisted processing, original-based reprocessing, and per-user document retrieval
  preferences are implemented and verified locally, pending publication. Frontend runtime and
  UX work stay in the separate repository and consume served OpenAPI. No hosted migration,
  production enablement, or deployment is claimed.
- Storage is optional infrastructure (`MY_AGENTS_STORAGE_PROVIDER=disabled` by default). The
  existing API process with persistent Product DB supports extraction and cleanup retries; no new
  Cloudflare Worker or paid Render service is required. The approved S3 dependency is `boto3`.
- Preserve immutable originals, verify actual bytes before activation, reserve pending/copy
  capacity (including separate staging reservations), keep the current searchable representation
  until replacement succeeds, and preserve separate lifetimes for group publication copies. Guests retain standard multipart ingestion.
- Local evidence above includes offline backend/frontend checks, existing-PostgreSQL migration
  preservation, real R2/API/BFF/browser integration, and one live OpenAI fidelity sample. Remaining
  limits include gated skipped checks, broader AI quality/latency and hosted load, production
  credentials/CORS/schema rollout, and a full real-time staging-expiry wait. Legacy originals
  cannot be backfilled from extracted text. The known frontend baseline failure remains separate.
- Retrieval preference does not resolve full follow-up query/document contextualization or
  adaptive surrounding-context expansion. Those remain explicit quality follow-ups.
- [Current contract](./product-chat-service/44-private-document-files-and-preferences.md);
  [architecture learning note](./learning/project-notes/private-originals-and-atomic-document-processing.md).

### Active: document-answer reliability

Document-answer reliability is implemented and verified locally, pending hosted rollout:
embedding-space identity, legacy keyword fallback with explicit re-ingestion, query-bearing Jev
excerpts, optional cross-encoder tokenizer windows, and model-aware final text budgets. No extra
worker service or frontend change is needed. Live/held-out quality and optional cross-encoder host
measurements remain separate from the offline and PostgreSQL acceptance evidence.
See [current contract](./product-chat-service/43-document-answer-reliability.md) and
[scope and acceptance criteria](#following-retrieval-move-tokenizer-aware-retrieval-and-embedding-index-safety).

### Deferred: attachment-free artifact generation

Do not schedule this as the immediate next task. The current document workspace requires selected
attachments even though its Hosted Shell and artifact pipeline could technically create files from
the user's prompt alone. A future General Assistant-owned typed `create_artifact` capability may
activate an empty hosted container for explicit requests such as creating an HTML or Markdown file,
while reusing the existing artifact, expiry, authorization, usage, and download contracts. The RAG
Agent remains responsible for retrieval, not output generation. Natural-language activation versus
an explicit frontend format control, ambiguity handling, account-credit limits, and required tool
choice remain owner decisions. See the deferred extension in
[`25-openai-document-workspace.md`](./product-chat-service/25-openai-document-workspace.md).

### Deferred: continue without document selection

Deferred by the owner's decision on 2026-09-05; reconsider only if explicitly requested.
Missing human input must leave execution paused until answered, cancelled or expired. Silence is
not approval, and mandatory human decisions must not be bypassed through a fallback answer.
The frontend request was clarified with Claude on 2026-09-05: Cancel remains terminal and already
persists cancelled status plus an event; only an assistant message is absent. Frontend `9c8e365`
ships the refresh-safe visible cancellation notice. Do not schedule a new model call
on Cancel or create a redundant stored acknowledgement to replace that notice.

A future explicit “continue without choosing” answer could resume the graph and produce a normal
stored reply, with honest source limitations. Define the semantic answer, eligibility and cost
policy before implementation. Actual cancellations must retain their notice even if continuation
ships. See the [interaction contract](./product-chat-service/27-agent-frontend-interaction-contract.md#cancellation-and-declining-a-clarification).

### Deferred: Responses API assistant phase round-tripping

Keep the current answer, reasoning-summary, trace, citation, and SSE user experience unchanged.
Before expanding provider-managed or tool-heavy answer flows, revisit OpenAI Responses API
assistant-message `phase`: user messages must not receive it; `commentary` must not be mistaken for
the completed answer; `final_answer` is the only phase that should enter normal answer streaming and
transcript persistence; and manually replayed assistant history must preserve phase values. The
ordinary provider currently replays plain assistant text without `phase`, does not use
`previous_response_id`, and does not filter output text by phase. This is acknowledged but not
scheduled. Intent, current behavior, adoption triggers, and acceptance requirements are recorded in
[`openai-responses-assistant-phase.md`](./idea/openai-responses-assistant-phase.md).

### Following retrieval move: tokenizer-aware retrieval and embedding-index safety

This milestone does not force one tokenizer across every model. It keeps
each model paired with its own tokenizer while preventing silent reranker truncation and incompatible
embedding-space comparisons. The cross-encoder alternative defaults to `BAAI/bge-reranker-v2-m3`; Jev is the default strategy; the
2026-07-14 safe effective-settings audit found an MS MARCO MiniLM runtime override whose English
WordPiece tokenizer reduced a representative 1,500-character Korean query/chunk pair from 2,388
tokens to the model's 512-token input. The same audit found that stored embeddings have no complete
provider/model/index identity and compatibility currently proves only equal vector length.

Accepted scope and verification criteria:

1. Establish Korean, English, and code fixtures against the current Jev default, including
   relevant evidence near the end of long chunks. Record quality, latency, and bounded-excerpt
   coverage before changing retrieval behavior.
2. Persist embedding provider/model/dimensions/encoding-or-preprocessing/index-version identity,
   exclude incompatible vectors even when dimensions match, and define the legacy-data/backfill path.
3. Make evidence windows and answer-context budgets model-aware; retain deterministic character
   caps as safe fallbacks and redacted truncation/usage evidence. Authorization precedes all inputs.
4. Evaluate `BAAI/bge-reranker-v2-m3` only when selecting the optional cross-encoder strategy.
   First verify effective settings; the July MS MARCO override is historical evidence, not a
   verified current setting. Add query-aware tokenizer windows and latency/memory measurements
   for that strategy before enabling it on the intended host.

Stop condition:

- Korean, English, and code fixtures expose tail-evidence loss and validate the chosen window policy.
- Query vectors cannot be compared with a different stored embedding index identity.
- Existing chunks and metadata profiles have an explicit compatible/re-embed migration decision.
- Token/usage observability remains redacted, and permission-first retrieval plus offline tests stay
  green. Cross-encoder readiness is a separate conditional gate, not a prerequisite for Jev.

Analysis and acceptance details:
[`docs/learning/project-notes/tokenizer-consistency-audit-and-rag-index-safety.md`](./learning/project-notes/tokenizer-consistency-audit-and-rag-index-safety.md).

### Parallel product milestone: controlled alpha deploy smoke and tester handoff

The product surface is now strong enough for a small trusted preview. Before sending the link, deploy the latest backend and frontend together, run migrations through the nickname/group-invitation/publish-request heads, refresh hosted OpenAPI evidence, and record a redacted smoke run.

Suggested smoke path:

1. Signup with required nickname -> approval/verification as configured -> login/session restore.
2. Create a group, invite a second user by email, accept the invitation as an existing account or complete invite-token nickname/password signup for a no-account recipient, and confirm the manager-only roster shows nickname but not email.
3. Create or upload a small supported personal source, create a publish request, review readable source preview/content, approve into a group KB, and ask a cited group-knowledge question.
4. Confirm route-addressable frontend group pages work for members, invitations, source spaces, and publish requests; keep per-item publish review in the drawer.
5. Record any issue in `docs/product-chat-service/15-deployment-troubleshooting-log.md` and do not broaden the invite until the smoke path is stable.

Stop condition:

- Latest backend tests/lint/format/diff checks pass.
- Latest frontend lint/typecheck/e2e/build passed in the frontend repo before deploy.
- Hosted smoke passes through auth, group invitation, document publish approval, one cited chat answer, and redacted run events.
- Tester invitation copy clearly says “alpha/product preview,” warns against sensitive uploads, and sets expectations about small-file ingestion limits.

### Near implementation milestone: Upstage-backed layout-aware ingestion foundation

This earlier provider proposal is deferred while the active [private document files and preferences](#active-private-document-files-and-preferences) milestone implements original retention and original-based reprocessing with local parsers and OpenAI-assisted cleanup. It does not authorize an Upstage integration. Parser caching, generalized PDF artifacts, and additional parser providers remain separate follow-ups. Historical scope lives in `docs/plan/upstage-integration.md`, with broader ideas in `docs/idea/layout-aware-ingestion-rag-agent.md`.

Suggested order:

1. Add original source-file retention through a local/dev storage provider plus production-ready storage abstraction.
2. Generalize the existing `document_parse_artifacts` layer for Markdown/HTML/layout metadata across PDFs and future providers, while keeping current `documents.content` compatibility.
3. Introduce a parser provider boundary so current local parsing and future Upstage parsing share one internal contract.
4. Add cost-aware routing and parse caching by source hash + provider/version/mode.
5. Add a re-extract + re-ingest path that can regenerate document text, chunks, embeddings, entities, and metadata from the retained original.

Stop condition:

- Old behavior still supports local/offline parsing and deterministic tests.
- New behavior can retain originals, write/reuse parse artifacts across parser providers, reuse cached parser output, and distinguish re-index from re-extract.
- Upstage can be enabled by config without becoming mandatory for all uploads or tests.

### Next milestone: hosted demo cleanup and smoke verification

The basic hosted path is now real enough to stabilize rather than keep adding features.
Render, Vercel, Neon, Resend HTTP, and `my-agents.dev` are wired for the public demo baseline.

Suggested order:

1. Run and record hosted smoke: signup -> email verification -> login -> small document upload/ingest -> chat with citation.
2. Deploy or verify the ingestion worker path for hosted demo: set `MY_AGENTS_INGESTION_EXECUTION_MODE=external_worker` on the web service and run `uv run python -m my_agents.ingestion_worker` as a separate worker process.
3. Record any new issue in `docs/product-chat-service/15-deployment-troubleshooting-log.md`.
4. Keep redacted `DEPLOY_DIAG` logs available; tune only noisy call sites after hosted signup/login/chat smoke remains stable.
5. Treat earlier free-tier ingestion slowness as historical evidence. The last recorded host was a paid Standard instance (1 CPU / 2 GB); verify current resources and worker execution before attributing new latency to hosting. Keep the smoke fixture small.

Stop condition:

- Hosted smoke passes through auth, email verification, login, one document path, and one cited chat answer.
- Deployment diagnostics remain redacted and intentionally available for hosted debugging.
- Backend remains green on pytest, Ruff check, Ruff format check, and diff check.

### Follow-up milestone: strict KB-first frontend gate

Backend knowledge-base path work is KB-first. The cross-repo gate remains for the separate
frontend to keep create/select KB → upload/create document inside that KB → ingest inside that KB
→ choose KB sources for chat as the primary UX. The handoff artifact is
`docs/product-chat-service/12-knowledge-base-path-openapi-handoff.md`, with a filtered OpenAPI
contract JSON at `docs/product-chat-service/12-knowledge-base-path-openapi-handoff.json`.

### Alternative next milestone: production RAG realism

Choose this instead if the priority is public demo quality around documents and citations.

Suggested order:

1. [done] Add file-upload metadata and text extraction boundaries.
2. [done] Keep parsers local/deterministic first.
3. [done] Add pgvector-backed ranking behind the existing permission filter.
4. Jev is the default second-stage reranker over top-k authorized candidates, with deterministic/cross-encoder alternatives. Next work is live quality/latency evaluation and truncation-aware evidence windows. Do not let a reranker see unauthorized chunks.
5. Add LLM query rewrite or context compression only after measuring retrieval quality.
6. [done] Add ingestion status transitions for queued/running/completed/failed.
7. Add tests proving unauthorized chunks never enter reranking, context, citations, or events.

Stop condition:

- A demo can upload/ingest a realistic document and retrieve cited answers with permission safety preserved.

### Public-demo guest mode boundary

Guest mode is now implemented only as a provider-free public-demo path. It is
disabled by default, creates explicit ephemeral guest identities, and enforces
single-session limits in backend state. It is not a durable anonymous quota
system, a multi-device guest account model, or a replacement for shared rate
limits.

## Shipped and completed index

- [x] **Shipped:** Session decision evidence with bounded, source-authorized recall.
  [Verification and rollout limits](./completed/session-decision-evidence.md).

- [x] **Completed:** 2026-10-17 hosted Markdown upload -> ingestion -> cited answer -> refresh
  smoke. Broader auth/group, idle/disconnect, worker, and provider-matrix checks remain open.
  [Evidence and retained test artifacts](./product-chat-service/41-production-smoke-evidence-2026-10-17.md).

- [x] **Shipped:** GPT-5.6 minimal-to-low normalization, frozen public effort vocabulary,
  and GPT-6 reasoning compatibility; integrated on both remote branches.
  [Evidence and limits](./completed/reasoning-and-bounded-decisions.md).
- [x] **Shipped:** Jev source selection, retrieval-method selection, and ContextForge intent
  decisions with deterministic fallback; integrated on both remote branches.
  [Evidence and limits](./completed/reasoning-and-bounded-decisions.md).

- [x] **Shipped:** Interactive guest trial reset and `guest reset` dispatcher command with preview-by-default, explicit apply, cancellation, and env forwarding. Validated: 890 tests passed, 14 skipped; lint/format clean. Published on `develop` (`1f654c5`); absent from remote `main` as of 2026-10-17. [Operator guide](../scripts/README.md#reset-a-previously-used-guest-trial-interactively).

- [x] **Shipped:** Guest answer runs/replays use the independent operator-controlled `MY_AGENTS_GUEST_ASSISTANT_MODEL`, defaulting to `gpt-6-luna`; capability metadata aligned. Validated: 882 tests passed, 14 skipped; lint/format clean. Live deployment verification remains pending. [Contract](./product-chat-service/35-assistant-model-preferences.md).

- [x] **Shipped:** One guest trial per email, shared DB limits, concurrent-safe code redemption, active-account re-login, legacy duplicate reconciliation, and operator reset (875 tests passed, 14 skipped; lint/format clean). Integrated on remote `main`; public policy fields verified 2026-10-17. Enforcement, PostgreSQL concurrency, and proxy-address verification remain pending. [Policy](./product-chat-service/40-guest-trial-abuse-protection.md).

- [x] **Shipped:** Opt-in expired guest cleanup implemented and validated (860 tests passed, 14 skipped; lint/format clean). Integrated on remote `main`; production enablement/execution and PostgreSQL concurrency verification remain pending. Opt-in post-expiry erasure, content-free audit/HMAC history, shared-resource deferral, and dry-run CLI. [Policy](./product-chat-service/39-expired-guest-cleanup.md).

- [x] **Shipped:** Env-gated operator registration alerts with safe worker shutdown and persistent-database isolation (845 tests passed, 14 skipped; lint/format clean). Integrated on remote `main`; production enablement and live inbox verification remain pending. Covers regular/invited signup and guest redemption with a durable delivery queue. Contract: [auth notifications](./product-chat-service/02-first-party-auth-sessions.md#operator-registration-notifications).

- [x] **Shipped:** Default Jev evidence reranking with offline/whole-pass fallback and local-only
  comparison logging — [current contract](./product-chat-service/37-jev-evidence-reranking.md).
- [x] **Completed:** Controlled 54-run reranking quality, warm latency, and API-usage benchmark —
  [protocol, redacted measurements and verdict](./performance/reranking-benchmark-2026-10-02.md).
- [x] **Completed:** English-default `.md` / Korean `.ko.md` naming with colocated topic pairs,
  updated navigation, and language-aware learning-note creation —
  [convention](./README.md#language-and-filenames).

- [x] **Shipped:** Conversation continuity, visible compaction, summarization model preferences,
  message attachments and registered-user file recall/retention —
  [scope, verification and owner browser testing](./completed/conversation-continuity.md).
  Database migration and hosted deployment remain separate.

- [x] **Shipped:** Static workspace image inputs with vision/file routing and validation —
  [completion evidence](./completed/workspace-image-inputs.md).

- [x] **Shipped:** Registered assistant model preferences, GPT-6.1/Astra compatibility, editable
  application effort defaults, and exposed model subset — [completion evidence](./completed/assistant-model-preferences.md).

- [x] **Shipped:** Dedicated RAG Agent controller/runtime boundary and bounded retrieval-tool selection. [Completion record](./completed/dedicated-rag-agent.md). Iterative/layout-aware extensions remain future work.
- [x] **Completed:** Atomic admission, shared answer finalization, and document-resolution maintenance integration. [Completion record](./completed/backend-maintenance.md).
- [x] **Shipped:** Mermaid rendering is included in frontend develop/main release `9c8e365`. [Completion record](./completed/mermaid-rendering.md). Feature-level production/accessibility/stress verification remains limited.
- [x] **Shipped:** Temporary conversation files and expanded artifact downloads are included in the released code. [Completion record](./completed/document-workspace.md). Capability enablement and production workflow verification remain separate.

This is concise navigation, not a second history document. New terminal milestones with substantial
scope, decisions, evidence, or limitations link to `docs/completed/<initiative-slug>.md`; small
milestones may remain as one self-contained row. Existing rows are preserved and will be compacted
incrementally when related work next touches them.

| Date | Milestone | Evidence |
| --- | --- | --- |
| 2026-09-02 | Replaced the ordinary final responder's blocking `ChatOpenAI.invoke()` call with real provider chunk streaming, while aggregating the same chunks for final reply/reasoning-summary persistence and preserving normal/resume/replay transport parity. | `my_agents/agents/general_assistant/responders.py`; `my_agents/api/conversations/graph_streaming.py`; `tests/test_responders.py`; `tests/test_graph_streaming.py`; normal/resume/replay SSE tests; bounded live compatibility smoke; bilingual README and streaming docs; learning regression note. |
| 2026-08-31 | Replaced broad default document HITL with authorization-first exact resolution, a bounded ranked shortlist, two private same-run filename refinements, and broad browsing only as the final fallback. Preserved V1 waiting checkpoints and fixed repeated-resume interrupt collection. | Interaction V2 schemas; retrieval resolver; general-assistant graph; conversation run/resume endpoints; `tests/test_interaction_contract.py`; `tests/test_graph.py`; `tests/test_full_document_retrieval.py`; `tests/test_conversations_api.py`; bilingual interaction contract and README pairs. |
| 2026-08-25 | Fixed valid many-small-chunk full-document reads so the 100-citation ceiling no longer erases all provenance. The runtime validates up to 2,000 overlapping chunks and retains 100 evenly distributed citations; the reported 190-chunk Markdown document now completes from first through last chunk. | `my_agents/knowledge/retrieval.py`; `my_agents/knowledge/routing.py`; `tests/test_full_document_retrieval.py`; RAG Agent README/changelog pair; permission-aware RAG docs; learning note 16. |
| 2026-08-24 | Completed the first semantic-intent full-document retrieval vertical slice and added fixed Luna standard/low RAG tool selection: one authorized user-selectable target, complete small-document reads, honest first-range coverage for large documents, typed coverage/event contracts, exact-target replay, checkpoint-safe response composition, and deterministic/provider-failure fallback. Automatic multi-range synthesis, adaptive surrounding-context expansion, and token-aware budgeting remain separate roadmap work. | `my_agents/agents/rag_agent/tool_selection.py`; `my_agents/agents/general_assistant/graph.py`; `my_agents/agents/general_assistant/rag_retrieval.py`; `my_agents/agents/rag_agent/retrieval.py`; `my_agents/knowledge/retrieval.py`; conversation schemas/events/serializers; `tests/test_rag_agent_tool_selection.py`; `tests/test_full_document_retrieval.py`; settings/env/docs. |
| 2026-08-09 | Added an unauthenticated runtime guest-policy contract, removed stale numeric limits from guest email copy, and raised repo defaults to 3 conversations, 20 prompts, and 5 document uploads. Provider delivery passed with a Resend test recipient, while hosted automatic approval remained inactive pending its deployment flag. | `my_agents/api/auth.py`; `my_agents/auth/schemas.py`; `my_agents/settings.py`; auth email templates; `tests/test_guest_access_api.py`; `tests/test_auth_email.py`; README pair; auth/deployment docs. |
| 2026-08-09 | Added stable additive API error codes, froze the persisted agent-event vocabulary and display-safe payload/trace schemas, and proved external-worker ingestion progress is visible through independent polling sessions. | `my_agents/api/errors.py`; `my_agents/conversations/schemas.py`; `my_agents/api/conversations/run_events.py`; `tests/test_api_error_contract.py`; `tests/test_agent_event_contract.py`; `tests/test_knowledge_ingestion.py`; README pair; observability/ingestion docs. |
| 2026-07-24 | Made permission-filtered hybrid retrieval the ContextForge default with independent vector and request-local BM25Okapi rankings fused by RRF over stable `chunk_id`, without a database migration. | `pyproject.toml`; `uv.lock`; `my_agents/knowledge/retrieval.py`; `my_agents/agents/context_forge/candidates.py`; `my_agents/agents/context_forge/fusion.py`; `tests/test_context_forge_reranking.py`; `tests/test_permission_aware_rag.py`; README and ContextForge README pairs. |
| 2026-06-25 | Added generic/repo-local performance workflow support, ingestion benchmark tooling, redacted ingestion timing panels, OpenAI metadata/embedding overlap, and lazy PDF classification; local Aliro PDF profile improved from 36.16s to 16.57s end-to-end while preserving parser/source/chunk/entity/relationship counts. | `.codex/skills/performance-optimizer/`; `.codex/skills/rag-performance-optimizer/SKILL.md`; `scripts/measure_ingestion_performance.py`; `my_agents/knowledge/timing.py`; `my_agents/knowledge/uploads.py`; `my_agents/knowledge/pdf_uploads.py`; `my_agents/knowledge/extraction.py`; `tests/test_knowledge_ingestion.py`; `tests/test_settings.py`; README pair; ingestion docs; performance logs; full suite `459 passed, 1 skipped`. |
| 2026-06-23 | Added DOCX-only upload, Markdown parse artifacts, ingestion/citation coverage, and legacy `.doc` rejection. | `my_agents/knowledge/office_uploads.py`; upload route descriptions; `tests/test_office_uploads.py`; `tests/test_knowledge_ingestion.py`; `tests/test_publish_requests.py`; ingestion docs. |
| 2026-06-22 | Added a graph-level source-selection gate so explicit KB bypass and common/web requests can skip ContextForge, removed language-specific general-assistant web-search hints, and delayed optional cross-encoder model loading until the first non-empty ContextForge rerank call. | `my_agents/agents/general_assistant/retrieval_gate.py`; `my_agents/agents/general_assistant/graph.py`; `my_agents/agents/general_assistant/rag_retrieval.py`; `my_agents/agents/general_assistant/responders.py`; `my_agents/agents/capabilities.py`; `my_agents/agents/context_forge/reranking.py`; `tests/test_retrieval_gate.py`; `tests/test_graph.py`; `tests/test_responders.py`; `tests/test_context_forge_reranking.py`; README and agent README pairs. |
| 2026-06-16 | Documented the General Assistant -> RAG Agent -> ContextForge architecture correction with a dedicated change report and review map. | `docs/product-chat-service/22-general-assistant-rag-agent-architecture-change-report.md`; product docs index; implementation tracking docs section. |
| 2026-06-16 | Added opt-in Prometheus timing metrics for internal performance and quality analysis without changing the frontend/product surface. | `pyproject.toml`; `my_agents/observability/metrics.py`; `my_agents/api/metrics.py`; `my_agents/api/__init__.py`; ContextForge/retrieval/embedding/graph/run timing hooks; `tests/test_metrics.py`; README pair; observability docs; `ROADMAP.md`. |
| 2026-06-14 | Product status review refreshed roadmap/tracking and marked the current version as controlled-alpha worthy after deploy smoke. | `docs/implementation-tracking.md`; `ROADMAP.md`; local docs consistency review; backend verification recorded above. |
| 2026-06-14 | Publish-request review became owner-actionable: backend responses expose source labels, filenames, excerpts, and source-document content lookup for confident approve/reject; frontend renders list-scale group management as dedicated routes while keeping per-request review in a drawer. | Backend commit `3812ef3`; frontend commits `5eefc77`, `58212af`, `19f33f0`; `tests/test_publish_requests.py`; `tests/test_kb_openapi_contract.py`; frontend `e2e/group-knowledge-v1.spec.ts`. |
| 2026-06-14 | Fixed no-account group invitations so token-proved invitees choose nickname/password only, keep email as sign-in identity, and accept membership in one flow. | `my_agents/groups/service.py`; `my_agents/api/groups.py`; `my_agents/auth/email_templates/`; `tests/test_group_invitations_api.py`; `tests/test_auth_email.py`; README pair; group/nickname contract docs. |
| 2026-06-14 | Implemented and documented the nickname signup and manager-only member roster contract. | `docs/product-chat-service/20-nickname-signup-member-roster-contract.md`; `docs/product-chat-service/20-nickname-signup-member-roster-contract.ko.md`; README pair; group-permission docs; implementation tracking. |
| 2026-06-10 | Added a thin ContextForge LangGraph `RetrievalGraph` wrapper as the conversation-run retrieval entrypoint and future agent tool/subgraph seam. | `my_agents/agents/context_forge/graph.py`; `my_agents/agents/context_forge/__init__.py`; `my_agents/api/conversations/retrieval_context.py`; `tests/test_context_forge_contracts.py`; ContextForge README pair; retrieval architecture docs; targeted ContextForge/RAG tests. |
| 2026-06-07 | Added real streamed assistant-message replay and newest-first conversation list ordering for the chat sidebar. | `my_agents/api/conversations/endpoints/replay.py`; `my_agents/api/conversations/endpoints/conversations.py`; `tests/test_conversations_api.py`; `tests/test_kb_openapi_contract.py`; streaming frontend contract docs; `uv run ruff check . --no-cache`; `uv run ruff format --check .`; `uv run pytest -q` (306 passed, 2 skipped). |
| 2026-06-06 | Added RAG Agent contracts for the agentic RAG workflow and compact localized trace payloads for run responses/SSE/events. | `my_agents/agents/rag_agent/`; `my_agents/api/conversations/agent_trace.py`; `my_agents/api/conversations/run_events.py`; `my_agents/api/conversations/run_lifecycle.py`; `my_agents/api/conversations/serializers.py`; `my_agents/api/conversations/endpoints/stream.py`; `my_agents/conversations/schemas.py`; `tests/test_rag_agent_contracts.py`; `tests/test_conversations_api.py`; RAG Agent README pair; local targeted Ruff/pytest evidence. |
| 2026-05-27 | Added external-worker ingestion mode so hosted async document ingestion no longer needs to run inside the web request process. | `my_agents/knowledge/ingestion_worker.py`; `my_agents/ingestion_worker.py`; `my_agents/api/documents.py`; `my_agents/settings.py`; `.env.example`; `tests/test_knowledge_ingestion.py`; `tests/test_settings.py`; README pair; Render migration/troubleshooting docs. |
| 2026-05-27 | Basic hosted deployment and CI/CD baseline proven with Render backend, Vercel frontend, Neon Postgres, Resend HTTP email, verified `my-agents.dev`, and frontend auth email landing routes. | Backend commits `7a3b864`, `a6975cc`, `e455774`, `4f0b0b0`; frontend commit `7ade1aa`; `docs/product-chat-service/14-render-migration-and-rollback-notes.md`; `docs/product-chat-service/15-deployment-troubleshooting-log.md`; hosted logs showing `POST /auth/signup 201 Created` and `auth.email.resend_http.completed`. |
| 2026-05-26 | Email-gated guest requests added so the browser receives only an acknowledgement while operators issue one-time codes manually. | `my_agents/auth/service.py`; `my_agents/api/auth.py`; `my_agents/auth/models.py`; `alembic/versions/20260526_0016_guest_access_requests.py`; `scripts/issue_guest_access_code.py`; `tests/test_guest_access_api.py`; `docs/product-chat-service/02-first-party-auth-sessions.md`. |
| 2026-05-24 | Added ContextForge as the dedicated RAG retrieval-agent service boundary with structured entity extraction and endpoint enumeration retrieval. | `my_agents/agents/context_forge/`; `my_agents/knowledge/models.py`; `my_agents/knowledge/extraction.py`; `my_agents/knowledge/retrieval.py`; `my_agents/api/conversations/retrieval_context.py`; `my_agents/api/conversations/run_events.py`; `alembic/versions/20260524_0014_structured_knowledge_entities.py`; `tests/test_context_forge_contracts.py`; `tests/test_context_forge_structured_retrieval.py`; README pair; ContextForge README pair; `ROADMAP.md`. |
| 2026-05-24 | Added an OCR page cap for the Tesseract PDF fallback and moved lightweight text extractors before heavyweight Docling/OCR fallback, preventing image-heavy PDFs from monopolizing synchronous upload requests. | `my_agents/knowledge/pdf_uploads.py`; `my_agents/api/documents.py`; `my_agents/settings.py`; `.env.example`; `tests/test_knowledge_ingestion.py`; `tests/test_settings.py`; README pair. |
| 2026-05-24 | Added optional ContextForge cross-encoder reranking and Rich role-handoff debug traces behind env settings while preserving deterministic offline defaults. | `my_agents/agents/context_forge/reranking.py`; `my_agents/agents/context_forge/debug.py`; `my_agents/agents/context_forge/service.py`; `my_agents/settings.py`; `.env.example`; `tests/test_context_forge_reranking.py`; README pair; ContextForge README pair; `ROADMAP.md`. |
| 2026-05-21 | Added a local Docker pgvector helper for pulling DockerHub pgvector/Postgres, writing ignored backend env wiring, running Alembic, and executing the gated migration smoke. | `scripts/dev_pgvector.py`; `tests/test_dev_pgvector_script.py`; `.env.example`; README pair; `docs/product-chat-service/08-postgres-alembic-neon.md`. |
| 2026-05-22 | Fixed and documented the Postgres parallel-ingestion deadlock caused by shared entity names racing on `entities.name`. | `my_agents/knowledge/extraction.py`; `tests/test_knowledge_ingestion.py`; `docs/learning/06-parallel-ingestion-postgres-deadlock.md`; `docs/product-chat-service/05-knowledge-ingestion-extraction.md`; `docs/product-chat-service/08-postgres-alembic-neon.md`. |
| 2026-05-22 | Added additive async document ingestion with extraction-run progress fields, direct polling, in-process background execution, and permission-safe tests. | `my_agents/api/documents.py`; `my_agents/knowledge/extraction.py`; `my_agents/knowledge/models.py`; `my_agents/knowledge/schemas.py`; `alembic/versions/20260522_0008_async_extraction_progress.py`; `tests/test_knowledge_ingestion.py`; `tests/test_migrations.py`; README pair; `docs/product-chat-service/05-knowledge-ingestion-extraction.md`. |
| 2026-05-21 | Added Slice B pgvector chunk storage and permission-filtered SQL vector search with JSON/SQLite fallback. | `alembic/versions/20260521_0007_pgvector_chunk_embeddings.py`; `my_agents/knowledge/models.py`; `my_agents/knowledge/extraction.py`; `my_agents/knowledge/retrieval.py`; `tests/test_migrations.py`; `tests/test_permission_aware_rag.py`; README pair; `docs/product-chat-service/05-knowledge-ingestion-extraction.md`; `docs/product-chat-service/06-permission-aware-rag.md`; `docs/product-chat-service/08-postgres-alembic-neon.md`. |
| 2026-05-21 | Extended document upload beyond PDF to Markdown and plain text while preserving PDF provenance and retrieval behavior. | `my_agents/api/documents.py`; `my_agents/knowledge/uploads.py`; `tests/test_knowledge_ingestion.py`; README pair; `docs/product-chat-service/05-knowledge-ingestion-extraction.md`. |
| 2026-05-21 | Retrieval routing and answer-mode metadata added before graph invocation. | `my_agents/knowledge/routing.py`; `my_agents/knowledge/retrieval.py`; `my_agents/api/conversations.py`; `my_agents/conversations/models.py`; `alembic/versions/20260521_0006_retrieval_routing_metadata.py`; `tests/test_retrieval_routing.py`; `tests/test_conversations_api.py`; `tests/test_permission_aware_rag.py`; README pair; general assistant README pair; `docs/product-chat-service/06-permission-aware-rag.md`. |
| 2026-05-21 | PDF/text ingestion sophistication improved with `pypdf`, better chunking/entity extraction, and 32-d deterministic embedding fixtures. | `pyproject.toml`; `uv.lock`; `my_agents/knowledge/pdf_uploads.py`; `my_agents/knowledge/extraction.py`; `tests/test_knowledge_ingestion.py`; README pair; `docs/product-chat-service/05-knowledge-ingestion-extraction.md`. |
| 2026-05-21 | Added Slice A embedding provider boundary with deterministic default, optional OpenAI embeddings through `langchain-openai`, and permission-first JSON cosine retrieval ranking. | `my_agents/knowledge/embeddings.py`; `my_agents/knowledge/extraction.py`; `my_agents/knowledge/retrieval.py`; `.env.example`; README pair; permission/observability tests. |
| 2026-05-21 | Provider-free public-demo guest access added with one-time codes, guest sessions, and backend limits. | `my_agents/auth/service.py`; `my_agents/api/auth.py`; `my_agents/auth/guest_limits.py`; `alembic/versions/20260521_0005_guest_access.py`; `tests/test_guest_access_api.py`; README pair; `docs/product-chat-service/02-first-party-auth-sessions.md`. |
| 2026-05-21 | Generic container deployment path and backend signup disable switch added for public demos. | `Dockerfile`; `.dockerignore`; `my_agents/settings.py`; `my_agents/api/auth.py`; `tests/test_auth_api.py`; README pair; `docs/product-chat-service/13-generic-container-deployment-path.md`. |
| 2026-05-20 | PDF parser rejects corrupted binary text and supports FlateDecode resume retrieval smoke. | `my_agents/knowledge/pdf_uploads.py`; `tests/test_knowledge_ingestion.py`; README pair; `docs/product-chat-service/05-knowledge-ingestion-extraction.md`. |
| 2026-05-20 | Resume/profile RAG fallback added for broad personal-document questions. | `my_agents/knowledge/retrieval.py`; `my_agents/api/conversations.py`; `my_agents/agents/general_assistant/graph.py`; `my_agents/agents/general_assistant/responders.py`; `tests/test_permission_aware_rag.py`; `tests/test_responders.py`; README pair; general assistant README pair; `docs/learning/05-resume-rag-fallback-after-broad-personal-questions.md`. |
| 2026-05-20 | Public visitor auth email/provider boundary added. | `my_agents/auth/email.py`; `my_agents/auth/dependencies.py`; `my_agents/settings.py`; `tests/test_auth_email.py`; `tests/test_settings.py`; `.env.example`; README pair; `docs/product-chat-service/10-frontend-demo-runbook.md`; `docs/product-chat-service/12-public-demo-deployment-readiness.md`. |
| 2026-05-20 | Strict V1 Phase 2 backend PDF upload/ingestion added. | `my_agents/api/documents.py`; `my_agents/knowledge/pdf_uploads.py`; `my_agents/knowledge/extraction.py`; `my_agents/knowledge/models.py`; `alembic/versions/20260520_0004_pdf_upload_provenance.py`; `tests/test_knowledge_ingestion.py`; README pair. |
| 2026-05-20 | Strict V1 Phase 1 backend auth/session hardening added. | `my_agents/settings.py`; `tests/test_auth_api.py`; `tests/test_cors_api.py`; `tests/test_settings.py`; `docs/product-chat-service/02-first-party-auth-sessions.md`; `docs/product-chat-service/10-frontend-demo-runbook.md`. |
| 2026-05-20 | Strict V1 Phase 0 backend contract/evidence map added. | `docs/product-chat-service/11-v1-phase-0-contract-freeze-evidence-map.md`; `docs/product-chat-service/README.md`; `docs/implementation-tracking.md`. |
| 2026-05-20 | Public demo deployment readiness runbook added. | `docs/product-chat-service/12-public-demo-deployment-readiness.md`; `docs/product-chat-service/README.md`; `docs/implementation-tracking.md`. |
| 2026-05-20 | Backend-only V1 API smoke helper added for the seeded demo path. | `scripts/local_demo_smoke.py`; `tests/test_local_demo_smoke.py`; `docs/product-chat-service/10-frontend-demo-runbook.md`. |
| 2026-05-20 | Local V1 demo seed helper added for verified user, text document, and extraction run. | `scripts/local_demo_seed.py`; `tests/test_local_demo_seed.py`; `docs/product-chat-service/10-frontend-demo-runbook.md`. |
| 2026-05-20 | Refresh-safe run detail and gated local auth dev outbox added for frontend demo verification. | `tests/test_conversations_api.py`; `tests/test_permission_aware_rag.py`; `tests/test_auth_api.py`; `tests/test_migrations.py`. |
| 2026-05-20 | Credentialed frontend CORS configuration and local frontend demo runbook added. | `tests/test_cors_api.py`; `tests/test_settings.py`; `docs/product-chat-service/10-frontend-demo-runbook.md`. |
| 2026-05-19 | Product conversation runs gained SSE progress and assistant-delta streaming plus frontend contract docs. | `tests/test_conversations_api.py`; `docs/product-chat-service/09-http-streaming-frontend-contract.md`. |
| 2026-05-19 | Local auth abuse protection added for account lifecycle endpoints. | `92 passed, 1 skipped`; Ruff check/format pass; in-process `AuthAbuseProtector`; README/env/learning docs updated. |
| 2026-05-18 | Product chat-service v0 backend foundation is in a strong test-backed state. | `84 passed, 1 skipped`; Ruff check/format pass. |
| 2026-05-18 | Portable implementation tracking added outside `.omx/`. | `docs/implementation-tracking.md` created and linked from root READMEs. |
| 2026-05-18 | Account lifecycle email verification and password reset implemented offline-first. | Local auth email boundary; verified-email login; password reset request/confirm; auth lifecycle token expiry/reuse tests. |

## Agent handoff checklist

Before starting a new workflow on any machine:

1. Read the task-relevant sections of this file, then use `docs/README.md` to route deeper reading.
2. Check `git status --short`.
3. Run or inspect the latest relevant tests.
4. Update this file if your workflow changes completion, priorities, or known gaps.
5. Compact newly terminal work according to `docs/README.md`; do not preload completion records
   unless the task needs history or regression context.
6. Keep `.omx/` notes as local-only; do not rely on them for cross-machine continuity.
### 2026-06-07 — Group upload hidden staging boundary

- Added `KnowledgeBasePurpose` and a `team_upload_staging` purpose for private upload buffers.
- Added `POST /knowledge-bases/team-upload-staging` to create/reuse a hidden personal staging KB for group document publication.
- Excluded staging KBs from normal KB lists, chat selected/all source resolution, retrieval filters, and whole-KB publish requests.
- Preserved document-copy publication: staged documents can be copied into a target group KB, and only the approved group copy is ingested/retrieved.
- Captured the service flow in `docs/product-chat-service/18-team-upload-staging-flow.md` and the Korean companion note.

Verification so far: targeted pytest for staging publish/retrieval, OpenAPI contract, and Alembic head migration.
