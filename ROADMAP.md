# ROADMAP — my-agents backend

This roadmap tracks the backend functionality needed for the product chat service, using the current codebase and preserved planning decisions.

For cross-machine handoff and the shortest answer to **"what should we do next?"**, start with [`docs/implementation-tracking.md`](./docs/implementation-tracking.md). This file is the companion detailed checklist/backlog; keep both files aligned when roadmap status changes.

## Status legend

- `[x]` Implemented and test-backed enough for the current thin slice.
- `[~]` Partial foundation exists, but it is not production-depth yet.
- `[ ]` Not implemented yet.
- `[later]` Intentionally deferred beyond the near-term backend roadmap.

New or actively revised initiatives use the named lifecycle states `Proposed`, `Active`, `Deferred`,
`Shipped`, `Completed`, `Canceled`, and `Superseded`. Legacy `[~]` and `[later]` markers are
grandfathered until their initiative is next touched rather than being rewritten mechanically.

## Roadmap maintenance policy

- [`docs/implementation-tracking.md`](./docs/implementation-tracking.md) is the sole mutable authority
  for current status, priority, sequence, gaps, and completion. This roadmap owns detailed scope and
  mirrors canonical status; resolve any disagreement in implementation tracking first.
- Use [`docs/README.md`](./docs/README.md) to route task-specific reading. Do not preload all ideas,
  plans, completion records, or historical evidence.
- Before marking work terminal, verify repository behavior and applicable tests, then update current
  behavior documentation. An uncommitted patch or feature branch is not shipped.
- Compact substantive completed detail into `docs/completed/<initiative-slug>.md`, leave one concise
  checked index link in implementation tracking, remove stale priority/gap language, and update this
  mirror in the same change.
- Preserve rationale, decisions, evidence, limitations, and inbound links before pruning detail.
  Completion archives never become current status authority and must not contain sensitive or
  machine-local runtime material.
- Run a maintenance pass whenever an initiative closes, the hot tracker becomes hard to scan,
  statuses disagree, routing becomes stale, or links break. Existing history is migrated
  incrementally rather than through unrelated bulk cleanup.

## Product milestone summary

```mermaid
flowchart LR
    V0["v0 assistant/router"] --> V05["v0.5 OpenAI + tests + CLI"]
    V05 --> V07["v0.7 service foundation"]
    V07 --> V1["v1 product chat service"]
    V1 --> V11["v1.1 production-like DB/deploy path"]
    V11 --> V12["v1.2 hosted public demo deployment"]
    V1 --> R1["dedicated RAG agent track"]
    R1 --> R1A["query planning + source policy"]
    R1A --> R1B["hybrid retrieval + reranking"]
    R1B --> R1C["retrieval eval loop + observability"]

    V0 --> V0Done["Done"]
    V05 --> V05Done["Done"]
    V07 --> V07Done["Mostly done"]
    V1 --> V1Wip["In progress"]
    V11 --> V11Wip["Partially done"]
    V12 --> V12Wip["Partially done"]
    R1 --> R1Done["Baseline implemented; extensions remain"]
```

Current honest status:

> 2026-10-17 reconciliation baseline, before this documentation update: remote `main` was `3b6fd23`; `develop` was `1f654c5`, one interactive guest-reset commit ahead. Reasoning compatibility and bounded Jev decisions are integrated. The [hosted document/chat smoke](./docs/product-chat-service/41-production-smoke-evidence-2026-10-17.md) passed upload, ingestion, cited answer, and refresh; broader feature gates remain open. Branch heads do not identify the serving deployment.

> The project is a strong **controlled-alpha product preview** after a fresh hosted deploy smoke: auth with required display nicknames, invite-only groups, manager-only rosters, personal/group knowledge bases, hidden group-upload staging, publish-request review, text/PDF/Markdown ingestion, permission-aware retrieval, citations, events, pgvector-backed Postgres retrieval with JSON fallback, SSE assistant streaming, Render backend deployment, Vercel frontend CI/CD, Neon Postgres, and Resend HTTP email through `my-agents.dev` exist as a coherent thin end-to-end slice. It is worth showing to trusted testers with alpha framing, but it is not production-ready because broad production ingestion performance, retrieval-quality evals/reranking, durable background queues, account/profile lifecycle, shared rate limits, stronger deployment-grade auth hardening, automated smoke/migration gates, and production security review remain.

## 1. Backend foundation

- [x] Backend-only FastAPI app; no frontend files in this repo.
- [x] App factory and ASGI entrypoint: `my_agents/api/__init__.py`, `main.py`.
- [x] Health endpoint: `GET /health`.
- [x] Domain-oriented API files under `my_agents/api/`.
- [x] Domain folders for auth, groups, conversations, knowledge, permissions, persistence, and agent runtime.
- [x] Typed Pydantic request/response contracts.
- [x] Deterministic mode for tests and credential-free smoke checks.
- [x] OpenAI-backed default response mode through `langchain-openai` / `ChatOpenAI`.
- [x] Safe `.env.example` with no secrets.
- [x] Korean and English root READMEs.
- [x] Product architecture docs under `docs/product-chat-service/`.
- [x] Learning notes under `docs/learning/`.

## 2. Assistant / LangGraph foundation

- [x] General assistant graph under `my_agents/agents/general_assistant/`.
- [x] LangGraph `StateGraph` with explicit state and route nodes.
- [x] Deterministic route classification.
- [x] Route labels and capability metadata for current/future assistant behaviors.
- [x] OpenAI-backed reply generation behind a provider boundary.
- [x] Deterministic reply provider for offline tests.
- [x] Legacy/dev chat endpoint: `POST /assistant/chat`.
- [x] Terminal CLI chat.
- [x] CLI token streaming through LangGraph `graph.stream(...)`.
- [x] Product chat uses the graph inside conversation runs.
- [x] Opt-in Product DB-backed long-term memory governance scaffold with settings, CRUD, suggest-confirm, provenance, staleness, and redacted run snapshots.
- [x] PostgreSQL-owned PostgresStore semantic memory projection with per-user opt-in, Product DB governance validation, and reconciliation; the separate `memory_graph` extraction/suggest-confirm workflow remains planned.
- [x] PostgreSQL-owned run-scoped PostgresSaver for bounded document-selection HITL/resume state; Product DB remains conversation history and audit truth.
- [x] Versioned protocol-neutral interaction contract for durable document selection, with typed resume answers, refresh recovery, and a documented AG-UI/A2UI adapter boundary.
- [x] System knowledge remains ambient internal context rather than a controllable interaction axis; document-selection options and resume validation exclude system KB documents.
- [x] Bounded RAG tool selection is exposed through the graph; broader tool workflows remain future work.
- [ ] Production multi-agent orchestration surface.
- [later] Additional specialized production agents beyond the current general assistant.

## 3. Auth and sessions

- [x] **Shipped:** Interactive guest trial reset and `guest reset` dispatcher command with preview-by-default, explicit apply, cancellation, and env forwarding. Validated: 890 tests passed, 14 skipped; lint/format clean. Published on `develop` (`1f654c5`); absent from remote `main` as of 2026-10-17. [Operator guide](./scripts/README.md#reset-a-previously-used-guest-trial-interactively).

- [x] **Shipped:** Guest answer runs/replays use the independent operator-controlled `MY_AGENTS_GUEST_ASSISTANT_MODEL`, defaulting to `gpt-6-luna`; capability metadata aligned. Validated: 882 tests passed, 14 skipped; lint/format clean. Live deployment verification remains pending. [Contract](./docs/product-chat-service/35-assistant-model-preferences.md).

- [x] **Shipped:** One guest trial per email, shared DB limits, concurrent-safe code redemption, active-account re-login, legacy duplicate reconciliation, and operator reset (875 tests passed, 14 skipped; lint/format clean). Integrated on remote `main`; public policy fields verified 2026-10-17. Enforcement, PostgreSQL concurrency, and proxy-address verification remain pending. [Policy](./docs/product-chat-service/40-guest-trial-abuse-protection.md).

- [x] **Shipped:** Opt-in expired guest cleanup implemented and validated (860 tests passed, 14 skipped; lint/format clean). Integrated on remote `main`; production enablement/execution and PostgreSQL concurrency verification remain pending. Opt-in post-expiry erasure, content-free audit/HMAC history, shared-resource deferral, and dry-run CLI. [Policy](./docs/product-chat-service/39-expired-guest-cleanup.md).

- [x] **Shipped:** Env-gated operator registration alerts with safe worker shutdown and persistent-database isolation (845 tests passed, 14 skipped; lint/format clean). Integrated on remote `main`; production enablement and live inbox verification remain pending. Covers regular/invited signup and guest redemption with a durable delivery queue. Contract: [auth notifications](./docs/product-chat-service/02-first-party-auth-sessions.md#operator-registration-notifications).

- [x] First-party email/password signup: `POST /auth/signup`.
- [x] Login with app-owned opaque session cookie: `POST /auth/login`.
- [x] Logout with CSRF proof: `POST /auth/logout`.
- [x] Current user endpoint: `GET /auth/me`.
- [x] Argon2 password hashing with runtime-tunable cost for constrained hosts.
- [x] Server-side session table with hashed session tokens.
- [x] `Principal` contract for protected routes.
- [x] FastAPI auth dependencies.
- [x] Duplicate signup returns `409`.
- [x] Invalid login returns `401` and does not create an authenticated session.
- [x] Passwords and password hashes are not returned by API responses.
- [~] CSRF is currently used for logout; broader mutating endpoint CSRF policy should be revisited before public browser deployment.
- [x] Email verification flow: `POST /auth/verify-email`.
- [x] Hosted Resend HTTP email delivery through verified `my-agents.dev` sender, with SMTP still available as an alternate transport.
- [x] Password reset request/confirm flow with session revocation.
- [x] Local in-process abuse protection for signup, login, lifecycle-token guessing, and password reset attempts.
- [ ] Account deletion/export flow.
- [~] Shared/distributed rate limiting for multi-worker public deployment.
- [ ] OAuth account linking seam, e.g. Google/GitHub.
- [ ] Admin session revocation controls.
- [ ] MFA / passkeys.

## 4. Groups, membership, and authorization

- [x] Group creation and listing.
- [x] Group detail lookup with safe denial.
- [x] Invite-only group membership lifecycle: owner/admin email invitations, opaque token acceptance, resend/cancel/update pending invitations, and no public user discovery.
- [x] Manager-only accepted-member roster with display-only duplicate-allowed nicknames and no member emails.
- [x] Non-creating member role updates for already-active members.
- [x] Group owner/admin/editor/viewer foundation.
- [x] Personal-to-group knowledge publish requests: create/list/approve/reject for whole personal KBs and single-document copy into group KBs.
- [x] Document-level permission model.
- [x] Deny-by-default authorization service.
- [x] Safe `403`/`404` denial behavior where appropriate.
- [x] Permission tests for owner/member/outsider cases.
- [~] Permission model is intentionally small and should be expanded only when product behavior requires it.
- [ ] Organization/workspace model beyond simple groups.
- [ ] Public sharing links beyond email invitations.
- [ ] Audit trail for permission changes.
- [ ] Rich RBAC/ABAC policy layer.

## 5. Documents and knowledge bases

- [x] Create/list/read documents.
- [x] Patch document permissions.
- [x] Create/list knowledge bases.
- [x] Personal and group knowledge-base scope foundation.
- [x] Hidden `team_upload_staging` KB purpose for private group-upload staging before approval.
- [x] Link documents to knowledge bases.
- [x] Text document ingestion endpoint: `POST /documents/{document_id}/ingest`.
- [x] Extraction-run listing: `GET /documents/{document_id}/extraction-runs`.
- [x] Additive async ingestion start: `POST /documents/{document_id}/ingest/async`.
- [x] Direct extraction-run polling: `GET /documents/{document_id}/extraction-runs/{run_id}`.
- [x] Deterministic text chunking.
- [x] Deterministic embedding-like fixtures for tests/retrieval.
- [x] Entity extraction fixtures.
- [x] Entity mentions and co-occurrence relationships.
- [x] Extraction-run summaries.
- [x] Text ingestion still supports text already stored in the document.
- [x] Text-based upload API: `POST /documents/upload`.
- [x] Deterministic text-based PDF parser with metadata persistence and chunk page provenance.
- [x] UTF-8 Markdown and plain-text upload parser with metadata persistence.
- [~] Production parser coverage now includes local DOCX Markdown/block artifacts, while scanned/encrypted/compressed PDFs, legacy `.doc`, web pages, CSV/JSON structure, and richer layout fidelity remain future work. See [`docs/idea/layout-aware-ingestion-rag-agent.md`](./docs/idea/layout-aware-ingestion-rag-agent.md) for the layout-aware parser artifact plan that feeds a future tool-using RAG Agent graph beyond the current contract graph.
- [~] Hosted PDF/Markdown ingestion works for supported text-based files and now has an external-worker execution mode; production-quality ingestion still needs deployment wiring, stale-run recovery, parser policy tuning, and larger/runtime-isolated resources.
- [ ] **Active (status mirror):** Private R2 original storage, direct uploads, permission-checked downloads, quota reservations, independent publication copies, and retryable cleanup are implemented and verified locally, pending publication. No extra worker service is required. See [canonical status](./docs/implementation-tracking.md#active-private-document-files-and-preferences).
- [ ] **Active (status mirror):** Standard/AI-assisted processing and original-based reprocessing preserve the previous searchable representation until the candidate commits. Existing ingest re-indexes active text; historical originals require re-upload. Registered user retrieval/ingestion defaults are server-owned. See [current contract](./docs/product-chat-service/44-private-document-files-and-preferences.md).
- [~] Ingestion failure recovery stores failed run status and safe error; partial artifact cleanup remains minimal.
- [ ] Document deletion and cascading cleanup policy.

## 6. Retrieval, RAG, and citations

- [x] Permission-aware retrieval service.
- [x] Retrieval starts from authorized document chunks only.
- [x] Deterministic direct term matching over authorized chunks.
- [x] Entity/relationship expansion limited to authorized chunks.
- [x] Product conversation run composes authorized context into the answer.
- [x] Citations are persisted and returned in run responses.
- [x] Run responses distinguish the full user-visible `consulted_sources` set from conservative answer-supported `citations`; legacy runs expose `consulted_sources=null` instead of receiving unverifiable attribution retroactively.
- [x] Citation rows expose human-readable document and knowledge-base names so product UIs can group chunk-level provenance into one entry per document and hide internal IDs/snippets.
- [x] Negative tests for permission leakage.
- [x] Redacted event payloads avoid raw private content.
- [x] Real embedding generation provider boundary.
- [x] JSON-backed semantic cosine ranking over authorized chunks as the first real-embedding slice.
- [x] pgvector schema columns and extension usage.
- [x] Permission-filtered SQL vector search before ranking enters app memory on Postgres, with JSON/SQLite fallback.
- [x] **Shipped (status mirror): Dedicated RAG Agent baseline.** `rag_agent` is the public runtime/tool boundary called by the general assistant; ContextForge is its internal permission-first focused-retrieval engine. Bounded Luna tool choice selects focused or comprehensive retrieval. See [completion record](./docs/completed/dedicated-rag-agent.md) and [canonical status](./docs/implementation-tracking.md#shipped-and-completed-index).
- [ ] Iterative evidence-driven retrieval orchestration, production hybrid tuning, and richer layout-aware ingestion remain extensions, not part of the completed boundary milestone. See [layout-aware ingestion](./docs/idea/layout-aware-ingestion-rag-agent.md).
- [x] Agentic RAG V1 — RAG Agent contract surface: `my_agents/agents/rag_agent/` names ContextForge as the Retrieval Agent and adds a dedicated deterministic graph form plus planner/verifier coverage for compact localized ko/en trace stages without moving authorization/retrieval/provider work out of service layers.
- [x] Treat structured document questions as a production-level RAG requirement, not a demo nicety. Motivating case: a user uploads a PDF API reference and asks “list the API endpoints,” but generic vector/keyword retrieval misses chunks because the document lists `GET /...`, `POST /...`, etc. without saying “these are available endpoints.”
- [x] Ingestion-time structured/entity extraction for domain-shaped artifacts, starting with API docs: detect HTTP method/path patterns, OpenAPI-like tables, request/response sections, config keys, commands, error codes, database tables, and other enumerable entities with source page/chunk provenance.
- [x] Query-time intent routing for enumeration/structured extraction questions such as “list endpoints,” “show env vars,” “what commands are documented,” or “list error codes,” so the RAG agent can retrieve by extracted entity type rather than relying only on semantic similarity to the user wording.
- [ ] Structured retrieval/answer contracts for extracted entities, e.g. endpoint tables with method, path, summary, source document/page, confidence, and missing/ambiguous-source notes.
- [~] RAG source policy for unified `knowledge_base_selection` across authorized personal, published, and group KBs exists for the current product path; owner-private transcripts, membership-scoped group knowledge, hidden staging exclusion, and no source leakage are covered, while deletion/retention edge cases still need production hardening.
- [~] Hybrid retrieval strategy: independent permission-filtered vector and request-local `BM25Okapi` lexical rankings now use `chunk_id`-keyed Reciprocal Rank Fusion (`k=60`) by default, alongside graph/entity/structured expansion. BM25 reuses authorized chunk text and needs no dedicated DB index or migration; production corpus caching/full-text indexing, multilingual tokenization, and retrieval-quality/latency evaluation remain guided by [`docs/product-chat-service/12-retrieval-agent-hybrid-reference.md`](./docs/product-chat-service/12-retrieval-agent-hybrid-reference.md).
- [~] Cross-encoder reranker stage over top-k authorized candidates after vector/full-text retrieval; the interface and `MY_AGENTS_RERANKER_MODE=cross_encoder` path exist, while production model packaging/latency evals remain follow-up work. Jev is now the default strategy; local tests stay offline through deterministic response mode and fake-model coverage. On small hosted runtimes, switch to deterministic mode if memory/startup latency becomes unstable.
- [ ] **Active, implemented locally — tokenizer-aware retrieval and embedding-index safety.** Migration `20261017_0041` records comparable embedding identities and preserves unknown legacy vectors for explicit re-ingestion. Jev uses query-bearing excerpts; optional cross-encoder windows use their own tokenizer; final answer text budgets identify their model/counting method. Offline fixtures and real PostgreSQL checks passed. Publication, broad live quality evaluation, and optional cross-encoder host readiness remain separate. See [the current contract](./docs/product-chat-service/43-document-answer-reliability.md).
- [~] **Read-only full-document pull tool for comprehensive document tasks.**
  - **Implemented vertical slice:** after private-knowledge delegation, a fixed `gpt-6-luna` standard/low RAG planner chooses `search_authorized_chunks` or `read_authorized_document_comprehensively`; deterministic mode, invalid tool output, and provider failure use a local semantic fallback. The graph resolves one authorized personal/group document, reuses typed document selection when needed, prepares coverage metadata, recalls memory, and answers through `respond_full_document`. Ordinary fact lookup, ordinary summaries, and section-specific questions stay on focused chunk retrieval.
  - **Authorization and read contract:** `RagAgentRuntime` exposes typed target-resolution and bounded extracted-text range reads. The authenticated principal and selected-KB scope come only from application runtime context; owner/group/explicit document permission is revalidated at every read, and ambient system documents are excluded from resolution, options, resume values, and full-document reads.
  - **Coverage and persistence contract:** normalized extracted text up to 24,000 characters is provided as complete coverage. Larger documents provide only the first 12,000-character half-open range and an unavoidable localized partial-review disclosure. Run responses/details expose compact `document_coverage`, and a redacted `full_document_read` event preserves offsets, totals, and latency without storing raw text. Overlapping authorized chunks retain citation provenance.
  - **Checkpoint boundary:** graph version `general-assistant-checkpoint-v2` stores only compact IDs, coverage metadata, retrieval snapshots, and an internal continuation cursor. The response node re-reads the authorized range at invocation time; raw full-document text is not written to checkpoint state, Product DB events, or application logs/traces.
  - **Non-goal:** this slice does not replace default chunk retrieval, inject every selected document, retain original upload bytes solely for this path, or allow document reads to bypass clarification, authorization, context budgets, or source-selection policy.
  - **Remaining before complete:** add automatic multi-range traversal and synthesis for large documents, provider/tokenizer-aware budgets and usage evidence, prompt-injection/eval coverage across entire documents, latency/quality comparisons against chunk retrieval, and a deployment procedure that drains or fails older waiting runs before the checkpoint graph-version change.
- [ ] **Adaptive surrounding-context expansion for focused retrieval.** Keep this separate from explicit comprehensive-document review. After normal hybrid retrieval, a bounded sufficiency decision may request adjacent chunks around one or more authorized anchor chunks when local context is needed for definitions, qualifications, cross-paragraph semantics, or continuation. The model may request expansion, but backend code must revalidate document authorization and selected-KB scope, constrain same-document ordinal/offset windows, cap rounds and token budget, rerank/repack the expanded candidates, and expose only compact redacted decision evidence. Retrieved neighbors are candidates, not automatic citations; only chunks materially supporting the final answer should appear as citations. Acceptance requires deterministic/offline fixtures, weak-context and no-expansion controls, permission-negative tests, citation-selectivity coverage, and quality/latency evidence.
- [ ] Query expansion stage for synonyms/related concepts while preserving original user intent.
- [ ] HyDE-style hypothetical-document retrieval path for broad conceptual questions when normal hybrid search under-recovers.
- [ ] Retrieval-quality eval set with precision/recall-style fixtures, expected source/chunk fixtures, and before/after comparison for hybrid, reranked, and HyDE paths.
- [~] RAG observability/debug surface for retrieved chunks, injected chunks, rejected chunks, score/source/reason metadata, and “why this source was used” explanations. ContextForge now emits redacted intent, candidate, injected, rejected, structured-entity, budget, source-count, and latency metadata; run responses/SSE/events also expose compact localized `agent_trace` steps. Richer UI/debug views remain.
- [x] Basic citation response metadata includes document/KB names, snippet, source filename/page,
  and supported `source_location_json`. Richer preview, consistent format-specific provenance,
  and confidence/source-audit UX remain follow-up work, not missing basic response fields.
- [later] Neo4j/Graphiti or dedicated graph database if graph traversal becomes core product behavior.

## 7. Scoped instruction profiles

This is the product-facing equivalent of repo-local `AGENTS.md`: durable Markdown instructions that shape how the assistant and future agents should behave for a user, group, or conversation. See [`docs/idea/scoped-agent-instructions.md`](./docs/idea/scoped-agent-instructions.md) for the motivating product idea and terminology notes. These instructions guide tone, format, domain assumptions, and workflow, but they must never bypass authorization, reveal hidden prompts, override safety rules, or grant access to documents/tools.

- [ ] Instruction profile model with scoped ownership: `user`, `group`, and optionally `conversation`.
- [ ] Precedence contract: application/developer safety rules > group/workspace instructions > personal user instructions > conversation-local instructions > current user message.
- [ ] Group instructions override personal instructions when they conflict, while personal instructions can still fill in non-conflicting style preferences.
- [ ] Markdown instruction body with safe length limits, version metadata, creator/updater audit fields, and enabled/disabled status.
- [ ] API endpoints to read/update the current user's personal instructions.
- [ ] Group admin endpoints to read/update group/workspace instructions.
- [ ] Instruction assembler that produces an explicit ordered instruction stack for conversation runs and future retrieval-agent calls.
- [ ] Tests proving instruction precedence, group membership authorization, disabled-profile behavior, and prompt-injection resistance for attempts to override app safety or document permissions.
- [ ] Redacted observability event that records which instruction profile IDs/versions influenced a run without exposing private instruction text to unauthorized users.
- [ ] Frontend contract for editing personal and group/workspace instructions.

## 8. Conversations, runs, events, and streaming

- [x] Create/list/read server-owned conversations.
- [x] Add/list conversation messages.
- [x] Run a conversation through `POST /conversations/{conversation_id}/runs`.
- [x] Conversation runs use server-owned message history.
- [x] Run responses include `run_id`, `reply`, route, handler, and citations.
- [x] List run history.
- [x] Read completed run detail with persisted reply, route, and citations.
- [x] List redacted run events: `GET /conversations/{conversation_id}/runs/{run_id}/events`.
- [x] Failed graph invocation persists a failed run and safe failure event.
- [x] Event types cover user message storage, retrieval completion, graph invocation, and answer composition.
- [~] Run event vocabulary differs from the larger `.omx` contract; current implementation is a thin safe subset.
- [x] HTTP progress and assistant-text streaming response for frontend chat.
- [x] SSE transport endpoint: `POST /conversations/{id}/runs/stream`.
- [x] `answer_delta` SSE events for incremental assistant text.
- [~] Async ingestion runner supports local in-process threads and hosted external-worker mode; durable queue/backend-worker supervision and stale-run recovery remain future work.
- [x] Cooperative run cancellation: `POST /conversations/{conversation_id}/runs/{run_id}/cancel`, cancellation events, no partial assistant persistence, and stale cancelling cleanup.
- [ ] Run retry.
- [ ] Rich failed-run detail table/model.
- [x] Polling-friendly extraction-run status transitions for pending/running/completed/failed.

## 9. Persistence, migrations, and database operations

- [x] SQLAlchemy database boundary.
- [x] Central model import helper.
- [x] Naming convention for migration-friendly constraints.
- [x] `MY_AGENTS_DATABASE_URL` setting.
- [x] Optional `MY_AGENTS_TEST_DATABASE_URL` setting.
- [x] Guarded `MY_AGENTS_AUTO_CREATE_TABLES` policy.
- [x] In-memory SQLite auto-create remains available for local/offline tests.
- [x] Alembic configuration.
- [x] Initial migration covering current service schema.
- [x] Postgres/Neon setup docs without secrets.
- [x] Optional external DB smoke test gated by `MY_AGENTS_TEST_DATABASE_URL`.
- [x] Postgres/Neon path is deployed for the hosted demo and verified through redacted runtime diagnostics.
- [x] Basic production deployment runbook/docs exist, including Render migration and troubleshooting notes.
- [x] Basic hosted public demo deployment path: Render backend Docker deployment, Vercel frontend production branch deployment, Neon Postgres, Resend HTTP email, health/startup smoke, and documented rollback/migration notes.
- [~] Deployment environment strategy uses platform env vars today; a dedicated secret manager remains future work.
- [~] Basic CI/CD exists through Render/Vercel Git integration; stronger gates for migrations, tests, smoke checks, image promotion, and rollback automation remain future work.
- [ ] Backup/restore plan.
- [ ] Data retention and deletion policy.
- [x] Seed/demo data command for local SQLite V1 demos.
- [x] Backend-only V1 API smoke command for the seeded local demo path.
- [ ] Automated migration step in deployment pipeline.

## 10. Observability, evals, and safety

- [x] Agent activity event table.
- [x] Redacted event payloads for frontend-safe activity display.
- [x] Deterministic eval helper module for grounding, leakage, redaction, and latency budgets.
- [x] Tests for event ordering and redaction behavior.
- [x] **Dynamic model-authored reasoning summaries.** Added bounded nullable
  `retrieval_planning` and `answer_synthesis` summaries, typed summary SSE/persistence, and
  refresh/replay reconstruction while keeping final answer text, verified `agent_trace`, and
  evidence separate. Raw chain-of-thought, prompts, provider traces, hidden provenance,
  credentials, and document body text remain forbidden. See
  [`28-dynamic-reasoning-summary-contract.md`](./docs/product-chat-service/28-dynamic-reasoning-summary-contract.md).
- [x] Tests keep OpenAI calls offline/mocked by default.
- [~] Evals are deterministic fixtures, not a production evaluation platform.
- [~] Structured application logging policy; permanent redacted deployment diagnostics exist and should be tuned into the broader logging policy.
- [~] Request IDs / correlation IDs exist in deployment diagnostics but need a durable production logging policy.
- [x] Opt-in Prometheus timing metrics for internal maintenance/quality analysis: `/metrics`
  behind `MY_AGENTS_METRICS_ENABLED` with request, conversation-run, ContextForge,
  retrieval-phase, embedding, reranker, and graph histograms.
- [~] Broader production metrics for token usage, retrieval counts, failure rates,
  dashboards, and alerts remain follow-up work.
- [ ] Prometheus + Grafana operations stack for common backend metrics: latency,
  request volume, error rate, worker/ingestion health, queue/stale-run signals, and
  system/resource saturation.
- [ ] Langfuse or LangSmith LLM observability for provider latency, token/cost
  metrics, trace/eval datasets, prompt/version tracking, and retrieval/answer-quality
  review.
- [ ] Retrieval UX quality profiles: define Fast / Balanced / Thorough modes that map
  to retrieval budgets such as candidate/vector limit, structured lookup, reranking,
  injected chunk count, and context char budget. Preserve the current high-quality
  behavior as the benchmark before reducing recall for faster product UX.
- [ ] OpenTelemetry or equivalent tracing for per-request waterfalls/distributed tracing.
- [ ] Cost monitoring and quotas for OpenAI-backed paths.
- [ ] Production safety review for auth, permissions, logging, and prompts.

## 11. Frontend integration contract

This repo remains backend-only. Frontend work belongs in a separate repository.

- [x] Backend exposes REST endpoints a frontend can call.
- [x] Auth uses browser cookie sessions.
- [x] Login returns safe user data plus CSRF token.
- [x] Product demo flow is documented: auth -> group/doc -> ingest -> conversation run -> citations/events.
- [x] Frontend can use SSE progress and `answer_delta` streaming instead of waiting only for full run responses.
- [~] Frontend-facing signup/login response parser expectations are documented in README examples but not generated as a typed client.
- [x] Document exact frontend auth/session flow, including cookies and CSRF headers.
- [x] Add explicit-origin CORS configuration for credentialed frontend requests.
- [x] Add gated local auth dev outbox for deterministic frontend signup/verify demos.
- [x] Add local SQLite demo seed helper for verified user, text document, and extraction run.
- [x] Add backend-only V1 API smoke command for health, auth, ingest, SSE, citations, and events.
- [x] Add refresh-safe completed run detail for persisted citations/reply.
- [x] Add streaming contract for chat UX.
- [x] **Shipped (status mirror):** Temporary conversation files are included in the released frontend/backend code; capability enablement and production workflow smoke remain separate. See [canonical status](./docs/implementation-tracking.md#shipped-and-completed-index) and [completion record](./docs/completed/document-workspace.md).
- [x] **Shipped (status mirror):** Mermaid rendering is integrated in frontend release `9c8e365`.
  Preserve Markdown fallback and strict rendering boundaries; AG-UI/A2UI remain future adapters.
  See [completion evidence and open verification](./docs/completed/mermaid-rendering.md) and
  [current contract](./docs/product-chat-service/30-rich-response-rendering-and-agent-ui-boundaries.md).
- [ ] **Deferred, not immediate — create downloadable artifacts without attachments.** Consider a
  General Assistant-owned typed `create_artifact` capability that activates the existing Hosted
  Shell workspace with zero or more attachments. Keep output formats closed and server-owned, reuse
  artifact authorization/expiry/usage/download contracts, and leave retrieval ownership with the
  RAG Agent. Natural-language activation, an optional frontend format control, ambiguity handling,
  and credit limits remain open decisions. See the deferred extension in
  [`25-openai-document-workspace.md`](./docs/product-chat-service/25-openai-document-workspace.md).
- [ ] **Deferred:** Preserve OpenAI Responses API assistant phases as provider-boundary
  compatibility work rather than a frontend feature: user messages omit phase, intermediate
  `commentary` stays separate from the completed `final_answer`, and manual assistant-history replay
  preserves phase unless a separately approved `previous_response_id` design owns continuation.
  Current intent, integration options, triggers, and acceptance requirements are recorded in
  [`openai-responses-assistant-phase.md`](./docs/idea/openai-responses-assistant-phase.md).
- [ ] Add OpenAPI/client generation workflow if useful.
- [ ] **Deferred (status mirror):** Consider an explicit continue-without-document-selection
  response, separately from terminal cancellation. The owner chose to keep current behavior on
  2026-09-05: missing input leaves execution paused and Cancel remains terminal. Reconsider only
  on explicit request; the existing cancellation notice does not require a new model call.
  See [canonical status](./docs/implementation-tracking.md#deferred-continue-without-document-selection)
  and [interaction boundary](./docs/product-chat-service/27-agent-frontend-interaction-contract.md#cancellation-and-declining-a-clarification).
- [x] Hosted frontend/backend auth verification path works after adding `/verify-email` and `/password-reset` frontend landing pages.

## 12. Testing and quality gates

- [x] Offline default test suite.
- [x] Auth/session tests.
- [x] Permission tests.
- [x] Conversation/run tests.
- [x] Knowledge ingestion tests.
- [x] Permission-aware RAG tests.
- [x] Agent observability/eval tests.
- [x] Migration tests.
- [x] Settings/database initialization tests.
- [x] Ruff lint and format gates.
- [~] Optional Postgres/Neon test is skipped unless `MY_AGENTS_TEST_DATABASE_URL` is set.
- [x] Dedicated streaming endpoint tests.
- [x] Upload/parser tests for supported PDF, Markdown, and plain-text ingestion.
- [x] Async ingestion progress/polling tests for both the local in-process runner and external-worker claim/process path.
- [x] Metrics endpoint/settings tests for opt-in exposure and timing histogram emission.
- [ ] Load/performance smoke tests for larger fixture data.
- [ ] Security regression tests for rate limits, CSRF coverage, and auth hardening.

## 13. Near-term recommended sequence

- [ ] **Active (status mirror):** Recoverable server-owned answer generation is implemented
  locally behind a default-off environment flag to keep the existing single-service deployment: queued jobs, independent worker,
  committed output, snapshot/cursor subscriptions,
  explicit Stop, and async resume/regeneration. [Runtime guide](./docs/product-chat-service/42-durable-answer-generation.md).
  Backend/frontend local verification passed, with the documented pre-existing frontend browser failure; hosted deployment is not claimed. Status follows
  [implementation tracking](./docs/implementation-tracking.md#recoverable-answer-generation).

- [x] **Completed:** The source-backed [message-to-answer walkthrough](./docs/product-chat-service/38-message-to-answer-service-flow.md)
  is owner-approved in English/Korean, with nine Mermaid views across six types and localized SVG exports.
  Runtime behavior is unchanged. See implementation tracking for verification.


- [x] **Shipped:** Static workspace image inputs (JPEG/PNG/WebP/GIF), vision/file routing,
  and pre-transfer validation are implemented on `develop`. Backend 765 passed / 13 skipped,
  frontend 399 unit / 18 workspace browser checks, OpenAPI/real-BFF refusal/guest checks passed.
  The owner reported a successful manual browser test; full provider matrix and the baseline
  file-drop failure remain separate. [Completion evidence](./docs/completed/workspace-image-inputs.md).

- [x] **Shipped:** Registered assistant model preferences, GPT-6.1/Astra reasoning compatibility,
  and a three-model exposed subset of the six-model API catalog are implemented on `develop`.
  Migration `20260930_0035` is required for existing databases. Backend 747 passed / 13 skipped;
  frontend 390 unit / 21 targeted browser tests and deterministic live-BFF checks passed.
  Production rollout/provider access and two baseline browser failures remain separate.
  [Completion evidence](./docs/completed/assistant-model-preferences.md);
  [current contract](./docs/product-chat-service/35-assistant-model-preferences.md).

- [ ] **Implemented locally, rollout pending (2026-11-21):** The catalog above is superseded.
  The API now supports and exposes exactly `gpt-6-luna`, `gpt-6.2-sol`, and `gpt-6.2-astra` (picker
  order `gpt-6.2-sol`, `gpt-6-luna`, `gpt-6.2-astra`); `gpt-5.6-luna`, `gpt-5.6-sol`, `gpt-6-sol`,
  `gpt-6.1-sol`, and `gpt-6-astra` are retired. Chat and document-workspace code defaults are
  `gpt-6.2-sol`; the fixed RAG planner is `gpt-6-luna`. Hosted migration `20261121_0044`,
  deployment, live provider access, and the frontend catalog refetch remain pending.
  [Current contract](./docs/product-chat-service/35-assistant-model-preferences.md#2026-11-21-retirement-of-earlier-model-versions).

- [x] **Shipped (status mirror):** GPT-5.6 minimal-to-low normalization and the frozen public
  effort contract are integrated on both remote branches (`6073312`). Publication is no longer
  pending. [Evidence and live-check limits](./docs/completed/reasoning-and-bounded-decisions.md).

- [ ] **Proposed:** User-configurable assistant style (friendliness and verbosity first;
  explanation level, format, and examples later). No per-user implementation is scheduled.
  [Proposal](./docs/idea/assistant-behavior-preferences.md); status follows implementation tracking.

- [x] **Shipped (status mirror):** GPT-6 reasoning compatibility, including Pro support and
  minimal-to-low normalization, is integrated on both remote branches (`2f2e836`). Live provider
  verification remains separate. [Evidence](./docs/completed/reasoning-and-bounded-decisions.md).

- [x] **Completed:** Markdown language naming uses `.md` English and
  `.ko.md` Korean, with colocated topic pairs and English root/agent READMEs. See the
  [current naming authority](./docs/README.md#language-and-filenames) and implementation tracking.

- [x] **Shipped:** Jev evidence reranking is the new default,
  with deterministic/cross-encoder alternatives and whole-pass fallback. A [54-run local benchmark](./docs/performance/reranking-benchmark-2026-10-02.md) supports the default with source-derived relevance/facet metrics and API-reported cost; broader held-out and production evidence remain open. See the [reranking contract](./docs/product-chat-service/37-jev-evidence-reranking.md).

- [x] **Shipped (status mirror):** Jev bounded decisions (source gate, RAG method, ContextForge
  intent) are integrated on both remote branches (`1e18c8d`). Live decision evaluation remains
  separate. [Evidence](./docs/completed/reasoning-and-bounded-decisions.md).

- [x] **Completed (status mirror):** Hosted upload -> ingestion -> cited answer -> refresh
  smoke passed on 2026-10-17. Backlog reconciliation is validated and recorded in this update.
  [Evidence and broader remaining gates](./docs/product-chat-service/41-production-smoke-evidence-2026-10-17.md).

Mermaid implementation/integration is complete; preserve its [completion evidence and open
verification](./docs/completed/mermaid-rendering.md) rather than scheduling a rebuild.
The next recommendation mirrors implementation tracking; it is not new implementation approval.

The immediate active implementation is [private document files and preferences](./docs/implementation-tracking.md#active-private-document-files-and-preferences): R2 originals, direct browser uploads, standard/AI-assisted processing, safe reprocessing, and registered-user retrieval priority. Backend/frontend local checks and real R2/API/BFF/browser integration passed, with the documented pre-existing frontend test failure; hosted rollout remains open. Follow-up query/document contextualization and neighboring-chunk retrieval are separate quality work.

1. **Active: document-answer reliability — implemented and verified locally; hosted rollout pending**
   - Delivered embedding provider/model/dimensions/encoding/preprocessing/version identity for new vectors and exclusion of unknown/incompatible spaces in JSON and PostgreSQL retrieval.
   - Preserved legacy keyword/BM25 retrieval with explicit re-ingestion; no guessed identity backfill or automatic paid calls.
   - Added English/Korean/code tail-evidence fixtures, bounded query-bearing Jev excerpts, optional cross-encoder tokenizer windows, and model-aware final text budgets.
   - Generated OpenAPI is unchanged. No frontend work or extra worker service is required. See [the current contract](./docs/product-chat-service/43-document-answer-reliability.md).
   - Remaining evidence: broader live/held-out quality and latency, plus optional cross-encoder host readiness. The old July MS MARCO override is historical evidence, not a claim that cross-encoder execution is currently active.
   - Status and acceptance evidence follow [implementation tracking](./docs/implementation-tracking.md#active-document-answer-reliability).

2. **Internal performance / quality analysis baseline**
   - Enable `MY_AGENTS_METRICS_ENABLED=true` only in local, staging, or trusted internal runs.
   - Use `/metrics` to compare request, conversation, ContextForge, retrieval-phase, embedding, reranker, and graph p95 before changing retrieval behavior.
   - Keep labels redacted and low-cardinality; do not turn metrics into a frontend product API.
   - Design Fast / Balanced / Thorough retrieval profiles only after the current high-recall baseline has measured latency and quality evidence.
   - Follow up with Prometheus + Grafana for common backend operations metrics.
   - Evaluate Langfuse vs LangSmith for LLM-specific latency, token/cost, trace, eval, and prompt/version metrics.
   - Add OpenTelemetry traces only after aggregate latency shows where per-request waterfalls are needed.

3. **Controlled alpha deploy smoke and tester handoff**
   - The September release is deployed, with owner-confirmed immediate chat recovery after the pool hotfix. Full feature smoke remains open; future backend contract cutovers must serve a compatible frontend first.
   - Run hosted smoke: signup with nickname -> email verification/approval as configured -> login -> group invitation/acceptance -> small document upload/ingest -> publish request review/approval -> cited group-knowledge chat.
   - Keep permanent redacted `DEPLOY_DIAG` logs available for hosted smoke/debug; tune noisy call sites only if needed.
   - Record smoke evidence and remaining risks in `docs/product-chat-service/15-deployment-troubleshooting-log.md` if anything new is found.
   - Invite only trusted testers at first, with explicit alpha framing and a warning against sensitive uploads.

4. **Hosted ingestion performance pass**
   - Earlier free-tier ingestion slowness is historical. The last recorded host was paid Standard (1 CPU / 2 GB); verify current resources and worker execution before diagnosing new latency.
   - Prefer small Markdown/plain-text/native-text PDFs for public demo.
   - Deploy `MY_AGENTS_INGESTION_EXECUTION_MODE=external_worker` with a separate `python -m my_agents.ingestion_worker` process before trying large files in production.
   - Add stale-run recovery, worker health checks, and parser policy controls before treating ingestion as production-grade.
   - Consider disabling `MY_AGENTS_RERANKER_MODE=cross_encoder` on tiny hosts if memory pressure affects ingestion or startup.

5. **Deployment hardening**
   - Keep Render/Vercel/Neon/Resend as the current basic CI/CD demo path.
   - Add automated smoke checks, migration run evidence, rollback steps, and secret rotation notes before calling it production.
   - Keep AWS/ECS-lite as an optional future migration path, not the immediate next requirement.

6. **Production-ish auth hardening**
   - Promote local auth abuse protection to a shared limiter when deployment topology requires it.
   - Keep the offline/local auth email boundary testable.
   - Resend HTTP integration and notes already exist; verify actual inbox delivery and failure handling during broader hosted auth smoke.

7. **Scoped instruction profiles**
   - Add user and group/workspace instruction profiles as durable Markdown guidance for assistant and future agent behavior.
   - Enforce precedence explicitly: group/workspace instructions override personal instructions, but neither can override app safety, security, or document-permission rules.
   - Propagate the assembled instruction stack into conversation runs, retrieval-agent planning, and observability metadata.

8. **Real retrieval upgrade / retrieval-agent track**
   - Keep the embedding provider boundary and JSON-backed semantic ranking as the deterministic fallback.
   - Treat pgvector as the first-stage candidate retrieval accelerator on Postgres, not the final relevance judge.
   - Keep permission filtering before every retrieval/reranking step.
   - Extend the existing RAG Agent/ContextForge boundary instead of introducing it again. Query expansion, HyDE, layout-aware section/table tools, and deeper retrieval eval reporting remain candidates beyond the implemented hybrid retrieval/reranking baseline.
   - Add bounded adaptive surrounding-context expansion for focused retrieval as a distinct milestone: a sufficiency decision may request same-document neighbors around authorized anchors, while deterministic service code owns authorization, ordinal/offset windows, round/token budgets, reranking, packing, and citation selectivity.
   - Extend the implemented read-only full-document vertical slice with automatic multi-range traversal and synthesis. Keep it limited to explicit comprehensive-document intent, one resolved authorized document, bounded reads, and chunk/page/offset citation provenance.
   - Add ANN/vector indexes only after the fixed production embedding dimensionality and backfill policy are settled.

9. **Production ingestion upgrade**
   - Evolve the existing file upload/parser pipeline toward the layout-aware artifact plan in [`docs/idea/layout-aware-ingestion-rag-agent.md`](./docs/idea/layout-aware-ingestion-rag-agent.md).
   - [done for local/demo] Move ingestion start to an additive in-process async runner with polling.
   - [done for hosted baseline] Add an external-worker execution mode that keeps ingestion work out of the web request process.
   - [future] Replace DB polling with a durable queue and add stale-run recovery for production workers.
   - Store source provenance and parser errors safely.

## 14. Strict v1 phase gates

Phase 0 contract/evidence mapping is tracked in [`docs/product-chat-service/11-v1-phase-0-contract-freeze-evidence-map.md`](./docs/product-chat-service/11-v1-phase-0-contract-freeze-evidence-map.md). Use that map before starting the next strict v1 phase so backend evidence, frontend gates, docs evidence, owner repo, and known contract gaps stay aligned.

## 15. Definition of done for v1

The backend can be called v1 when all of the following are true:

- [x] A separate frontend can complete hosted signup/email-verification/login against the backend without using legacy `/assistant/chat`; full hosted product conversation smoke should still be recorded after each deployment.
- [x] Product chat supports SSE streaming with run status, incremental `answer_delta` events, persisted run detail, events, and cooperative cancellation.
- [x] Fresh Postgres/Neon database setup is migration-driven and documented end to end; automated migration execution remains separate deployment hardening.
- [x] Backend has a documented basic hosted deployment path with Render Docker deploy, Vercel frontend CI/CD, Neon, Resend HTTP email, health smoke, env handling, and rollback/migration notes.
- [x] ECS-lite or other production-grade deployment automation remains explicitly optional future hardening, not a v1 blocker.
- [~] Auth/session behavior is safe enough for a narrow public demo: hosted signup/email verification/login works with local in-process abuse limits; shared rate limiting and deeper review remain.
- [x] Permission-aware retrieval uses a real retrieval path: pgvector SQL search on Postgres, JSON/SQLite fallback, lexical/entity/metadata candidates, ContextForge fusion, and authorization-first filtering.
- [~] Retrieval has a dedicated ContextForge service boundary with hybrid candidate generation, default Jev reranking, and deterministic/cross-encoder alternatives. Query expansion, HyDE, production packaging, retrieval-quality eval evidence, and product-facing speed/quality profiles remain follow-up work.
- [ ] Scoped instruction profiles exist for users and groups/workspaces, with group-over-personal precedence and safe propagation into assistant/retrieval-agent runs.
- [x] Document ingestion supports realistic uploaded text-based file types: PDF with page provenance, Markdown, and plain text.
- [~] Citations include persisted document/chunk/snippet provenance and refresh-safe run detail; richer page/offset/source-preview/confidence metadata remains follow-up work.
- [x] Agent events are useful to the UI without exposing hidden chain-of-thought or unauthorized data; current events are redacted and covered by event/redaction tests.
- [x] Tests pass offline by default; latest full local backend verification should be read from `docs/implementation-tracking.md` before release decisions.
- [ ] Optional Postgres/Neon smoke tests pass against a dedicated test database.
- [x] Korean and English READMEs remain accurate for the current backend status and setup surface.
- [x] No real secrets are committed or printed; tracked secret-like matches are safe placeholders only.

## Shipped: conversation continuity

- [x] **Shipped:** Shared history budgets, source-linked compaction, visible activity, summarization
  preference, message attachments and registered-user file recall/retention. Guests get text
  continuity only. Owner reported browser testing and approved publication. See
  [completion evidence](./docs/completed/conversation-continuity.md) and the canonical
  [shipped index](./docs/implementation-tracking.md#shipped-and-completed-index).
  Database migration and hosted deployment remain separate operations.

## Shipped: session decision evidence

- [x] **Shipped:** Private records of final packed document inputs and reported source-selection
  reasons; runtime-only, authorization-filtered prior-turn recall. Verified with 1,197 passing tests
  and clean lint/format. Migration and hosted rollout remain separate. See
  [completion evidence](./docs/completed/session-decision-evidence.md) and
  [implementation tracking](./docs/implementation-tracking.md#session-decision-evidence).
- [ ] **Deferred:** Real-provider explanation-fidelity evaluation and searching arbitrary earlier
  records beyond the initial bounded selection. No claim of private reasoning reconstruction.
