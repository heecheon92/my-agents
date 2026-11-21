# AGENTS.md — `my-agents`

This repository is a backend-only AI-agent project. It is intentionally small, incremental, and learning-oriented.

The current product shape is a FastAPI + LangGraph assistant/router foundation that uses OpenAI GPT variants through `langchain-openai` by default, with deterministic mode kept for offline tests and smoke checks.

## Product intent

- Build a collection of AI-agent backend capabilities incrementally.
- Keep the backend clean, inspectable, and testable before adding complexity.
- Do **not** add frontend code here. Frontend work belongs in a separate repository.

## Current architecture

- `main.py` exposes the ASGI app.
- `my_agents/cli.py` exposes a local terminal chat loop for the current graph.
- `my_agents/api/` owns the FastAPI app factory and route modules.
- `my_agents/answer_worker.py` owns opt-in durable answer execution independently of HTTP
  subscribers; `my_agents/conversations/durable_*` owns jobs, leases, and committed delivery.
  Disconnect never cancels a durable run. Keep output frames separate from metadata audit
  events, preserve per-run execution mode, and commit regeneration pruning with completion.
  See `docs/product-chat-service/42-durable-answer-generation.md` for setup and invariants.
- `my_agents/agents/general_assistant/graph.py` owns the current general assistant LangGraph `StateGraph`.
- `my_agents/agents/general_assistant/classifier.py` owns deterministic route classification for the general assistant.
- `my_agents/agents/general_assistant/responders.py` owns deterministic and OpenAI-backed reply composition for the general assistant.
- `my_agents/agents/capabilities.py` describes route capability metadata without claiming separate agents executed.
- Learning-only simulated-agent graph experiments live in the separate `~/Git/Playground/langgraph-playground` repository.
- `my_agents/knowledge/embedding_index.py` owns embedding-space identity. New vectors must carry
  provider/model/dimensions/encoding/preprocessing/version identity; never infer legacy provenance
  from equal dimensions. Preserve permission-first keyword fallback and explicit re-ingestion.
- `my_agents/storage/` owns private R2 originals, capacity reservations, and durable deletion.
  Product DB owns permissions and object references and must persist across restarts. Seal verified
  upload bytes under server-only keys; never ingest a mutable browser-upload object. Cleanup runs
  inside the existing API process. See `docs/product-chat-service/44-private-document-files-and-preferences.md`.
- `my_agents/knowledge/document_processing.py` owns standard and AI-assisted preparation. Preserve
  code/tables verbatim outside model calls and validate prose fidelity. Publish replacement text,
  chunks, metadata, and provenance atomically; retain the current index after a failed attempt.
  File-backed SQLite uses WAL on persistent local storage; PostgreSQL remains the deployment path.
- Document retrieval and ingestion defaults belong to per-user Product DB preferences. Pin retrieval
  priority at run admission, preserve it on resume, and preserve omitted preference PATCH fields.
- `my_agents/settings.py` owns environment-driven runtime configuration.
- `my_agents/model_defaults.py` owns the selectable model catalog and editable application default reasoning effort.
- `my_agents/schemas.py` owns Pydantic request/response contracts.
- `tests/` defines the behavior contract and must stay offline by default.

The graph currently has one production assistant/router path. Route labels and capability metadata describe behavior honestly; they are not proof that separate specialized agents ran. Simulation-only graph practice belongs in `~/Git/Playground/langgraph-playground`, not this backend repo.

## Hard constraints

- No frontend files, UI framework setup, or browser app scaffolding in this repo.
- OpenAI remains the generative provider. The approved narrow exception is OpenRouter
  Jev for source selection, RAG retrieval-method selection, ContextForge intent
  classification, and bounded authorized-excerpt reranking through `my_agents/decisions.py`;
  no other provider scope is approved. Jev is the default reranking strategy; deterministic
  response mode suppresses its network calls, and failures preserve the entire fused shortlist.
  Reranking sends only the query, synthetic candidate IDs, and bounded authorized excerpts;
  do not add conversation summaries, file notes, memory, or provider credentials to that state.
- Use `langchain-openai` / `ChatOpenAI` for ordinary OpenAI model access. The one
  approved exception is `my_agents/document_workspace/provider.py`, whose narrow
  OpenAI SDK adapter is required for Files, Containers, Hosted Shell, and Skills
  surfaces not exposed through `ChatOpenAI`, including typed image/file attachment input;
  keep that exception isolated and mocked
  in offline tests.
- Keep deterministic mode available for tests and offline smoke checks. The normal local response mode is OpenAI-backed and requires `OPENAI_API_KEY` before chat requests can succeed.
- Never commit real secrets. Do not read or print `.env` contents unless the user explicitly asks and understands the risk.
- Keep `.env.example` safe and secret-free.
- Do not claim live specialized agents, hosted deployment, frontend functionality, or memory behavior beyond the implemented opt-in long-term memory surface unless it is implemented and tested.

## Environment policy

Default local behavior:

```bash
MY_AGENTS_RESPONSE_MODE=openai
OPENAI_API_KEY=sk-your-project-key
```

Offline deterministic mode is available for tests and credential-free smoke checks:

```bash
MY_AGENTS_RESPONSE_MODE=deterministic
```

Optional knobs:

```bash
MY_AGENTS_OPENAI_TIMEOUT_SECONDS=30
MY_AGENTS_OPENAI_MAX_OUTPUT_TOKENS=300
MY_AGENTS_OPENAI_VERBOSITY=low
```

The optional temporary document workspace is disabled by default, forbidden to
guest sessions, and uses `gpt-6.2-sol` plus an OpenAI-hosted, network-disabled
container. New originals default to seven days, with conversation-scoped notes and a durable
provider cleanup outbox. Guests receive text-only continuity, never workspace files or notes.
Its full knobs and retention limits are documented in `.env.example`.

For memory architecture, do not treat LangGraph checkpointers as conversation history or long-term memory. Product DB remains the source of truth for visible transcripts/runs/citations/audit and memory governance. PostgreSQL deployments own baseline PostgresSaver and a rebuildable PostgresStore semantic projection; Store candidates must be revalidated against Product DB rows and per-user experimental memory settings control consent and eligibility. PostgresSaver uses `run_id` only for bounded HITL/resume execution state. OpenAI `previous_response_id` may be stored as one field inside compact graph/run state, but should not replace application state.

All agent-requested user input must use the versioned, semantic contract in `docs/product-chat-service/27-agent-frontend-interaction-contract.md`. Backend interactions describe required input, never frontend components or layout. Keep activity events separate from pending interaction state, require typed answers, and add future AG-UI/A2UI support only as a boundary adapter rather than a Product DB domain model.
Ambient system knowledge is automatically injected internal context, not a user-controllable source axis: never expose system KBs/documents as interaction options or accept them as resume selections.

## Guest trial eligibility

Guest access permits one trial per normalized email. The HMAC identity ledger survives account
cleanup; only an explicit operator reset grants another trial. Active-trial re-login must preserve
account identity, quota, and expiry. Keep issuance/redemption/reset atomic across workers through
`my_agents/auth/guest_policy.py` and `guest_access.py`; do not substitute process-local locks or
restore a create-new-user path for every code. Preserve the stable guest HMAC key and generic
public request responses. See `docs/product-chat-service/40-guest-trial-abuse-protection.md`.

## Reasoning compatibility policy

The public reasoning effort vocabulary is frozen: `none`, `minimal`, `low`, `medium`,
`high`, `xhigh`, `max`, in that order. Future model additions must not change the public
Literal, capability list, or request enum. Update `normalize_reasoning_effort()` in
`my_agents/reasoning.py` for model-specific compatibility and test all public options.
Maintain application-owned defaults, initially seeded from provider guidance, for the three API-supported model IDs in
`my_agents/model_defaults.py`. Default effort is selected by the chat/workspace model,
not an environment variable; registered users retain per-run overrides. GPT-6.2 Sol and GPT-6.2 Astra
map `none` and `minimal` to `low`, and support standard/pro reasoning.
Maintain exposed choices separately in `EXPOSED_ASSISTANT_MODELS` as a validated subset
of `SUPPORTED_ASSISTANT_MODELS`; hiding a
supported model must not reject or reset its API preference.
Registered assistant model preferences belong to Product DB; guests use the operator-controlled
`MY_AGENTS_GUEST_ASSISTANT_MODEL` (default `gpt-6-luna`), independent of the registered-user fallback. Pin the answer model at run admission and use it on resume. Ordinary model selection
must not change document workspace, decision, embedding, or metadata models.
Apply effective values before persistence and again at the provider boundary; preserve
request/replay/guest policy. See `docs/product-chat-service/26-run-reasoning-preferences.md`
for the mapping contract and known model-specific gaps.

## Dependency policy

- Use `uv` for dependency management.
- Add dependencies only when they support a clearly implemented milestone and, unless the user has explicitly approved the dependency, do not add them.
- For the approved PDF ingestion milestone, local extraction dependencies such as `pdfplumber`, `docling`, and user-approved PyMuPDF are allowed when they improve reliability; treat PyMuPDF licensing (AGPL/commercial) and Docling's heavyweight OCR/layout dependency footprint as explicit tradeoffs to document before further expansion. Avoid cloud-only extraction stacks unless the user explicitly approves that next stage.
- Prefer existing standard library, FastAPI, Pydantic, LangGraph, and LangChain/OpenAI primitives before adding packages.
- Do not add non-OpenAI LLM provider integrations unless the user explicitly reverses the current provider policy.

## Coding style

- Python target is defined in `pyproject.toml`.
- Use typed Pydantic schemas at API boundaries.
- Keep route handlers thin; put production-surface agent graph/classifier/responder logic under `my_agents/agents/<agent_name>/`.
- Put learning-only or simulation-only architectures in `~/Git/Playground/langgraph-playground`; do not add them back to this production backend unless explicitly promoted.
- Keep graph state explicit and small.
- Keep responses honest: classify, explain, and disclose current behavior.
- Prefer small, reversible changes with tests.

## Test and verification commands

Run before claiming completion:

```bash
uv run pytest -q
uv run ruff check . --no-cache
uv run ruff format --check .
```

For API smoke testing:

```bash
MY_AGENTS_RESPONSE_MODE=deterministic uv run uvicorn main:app --host 127.0.0.1 --port 8000
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/assistant/chat \
  -H 'Content-Type: application/json' \
  -d '{"message":"Plan my next backend milestone","history":[]}'
```

For terminal chat smoke testing:

```bash
printf 'Hello\n/exit\n' | MY_AGENTS_RESPONSE_MODE=deterministic uv run python -m my_agents.cli
```

Tests must not require `OPENAI_API_KEY`. Mock LangChain/OpenAI boundaries in tests.

## Incremental roadmap bias

Prefer this sequence:

1. Preserve deterministic classify/router contract.
2. Keep OpenAI-backed reply behavior as the normal local mode while preserving deterministic tests.
3. Keep current opt-in Product DB memory as a governance scaffold while migrating runtime recall/extraction toward LangGraph-native Store + `memory_graph`.
4. Extend the implemented run-scoped checkpointer only with bounded, typed HITL/resume interactions; never checkpoint ORM/runtime objects or use `conversation_id` as the thread boundary.
5. Store OpenAI `previous_response_id` only after graph/run state exists.
6. Add real tool/function capabilities one at a time with tests.
7. Add durable storage only when the behavior requires it.
8. Keep frontend separate.

## Documentation lifecycle

- `docs/implementation-tracking.md` is the sole mutable authority for status, priority, sequence,
  gaps, verification, and completion tracking; `ROADMAP.md` is its detailed companion mirror.
- Use `docs/README.md` as the documentation router and read only task-relevant current sources.
- Before compacting terminal work, update current behavior docs and preserve substantive scope,
  decisions, evidence, and limitations under `docs/completed/` when a concise index row is not enough.
- Follow the maintenance policy and definition of done in `docs/README.md` and `ROADMAP.md`; do not
  preload or treat completion records, ideas, or historical plans as current authority.

## Documentation expectations

Markdown language convention:

- `.md` is English by default; Korean documents use `.ko.md`.
- Put translations together in the same topic folder: `topic.md` and `topic.ko.md`.
  Do not create language-only `en/` or `ko/` folders or use `.en.md`.
- Preserve existing Korean-only learning notes as `.ko.md`; a rename does not require
  inventing an English translation. Keep machine-discovered names such as `AGENTS.md`
  and `SKILL.md` in English.

This repository maintains two README files:

- `README.md` is the English README.
- `README.ko.md` is the Korean README.

Rules for README maintenance:

- Always update both README files when user-facing setup, behavior, architecture, commands, or examples change.
- Each README must include a clear link to the other language variant near the top.
- Keep the two README files semantically equivalent, even if wording is localized rather than line-for-line translated.
- Do not leave one README stale after changing the other.
- If only one README exists when documentation work starts, create or restore the missing language variant.

Agent-level README convention:

- Every concrete production-surface agent implementation folder under `my_agents/agents/<agent_name>/` should have its own bilingual README pair.
- Concrete simulation-only implementation folders belong in `~/Git/Playground/langgraph-playground` and should keep their own documentation there.
- `README.md` is English.
- `README.ko.md` is Korean.
- Agent README files should cross-link to each other near the top, just like the repo-root READMEs.
- Agent README files should explain the agent purpose, file responsibilities, graph/tool flow, current behavior, planned extension seams, and relevant tests.
- Update the agent README pair whenever that agent's behavior, graph shape, tool policy, state contract, or extension guidance changes.

Learning documentation that supports the owner's learning path lives under `docs/learning/`. Keep the root numbered sequence for personal learning logs, and use subfolders such as `docs/learning/project-notes/` for focused project notes that came from conversations. Agent-generated project architecture docs that are not primarily learning logs should live outside `docs/learning/` (for the product chat service, use `docs/product-chat-service/`).

Reusable simulated-agent pattern references live in `~/Git/Playground/langgraph-playground/docs/agent-patterns/`. Personal my-agents-specific learning notes may remain under `docs/learning/project-notes/`, but runnable simulated-agent practice code belongs in the playground repo.

Rules for learning-oriented work:

- Treat this repo as a study project as well as a codebase.
- When implementation becomes more abstract, decide whether the explanation is for the owner's learning path or for project architecture. Learning-path material belongs under `docs/learning/`; project architecture docs can live in a project-specific docs folder.
- Create root numbered personal learning notes when the user wants a conversation lesson preserved as a personal log.
- Use learning subfolders, such as `docs/learning/project-notes/`, for focused project notes that should not pollute the root numbered sequence.
- Every personal learning note except `docs/learning/README.md` should include front matter with immutable `created`, refreshed `updated`, `status`, `topics`, and `related_code`.
- Every personal learning note should end with a concise `## Revision history` section.
- For new user-requested personal learning notes, prefer `uv run python scripts/learning_log.py` so numbering, front matter, revision history, and index updates stay consistent.
- For non-trivial bugs or model/tool failures, add or update a debug/fix learning note that records the symptom, root cause or hypothesis, rejected fixes, fix/mitigation, tests, and follow-up risks.
- Prefer step-by-step walkthroughs, request lifecycles, diagrams, vocabulary tables, and small exercises.
- Keep learning docs honest about what is implemented now versus future intent.
- Do not replace tests or README docs with learning notes; learning notes are an additional teaching layer.

Mermaid diagram guidance for Markdown work:

- When creating or updating any Markdown file, proactively consider whether a Mermaid diagram would improve readability or comprehension.
- Prefer Mermaid for architecture overviews, request lifecycles, graph/node flows, state transitions, sequence interactions, decision trees, and data relationships.
- Add a diagram only when it clarifies the explanation; do not add decorative diagrams that duplicate simple prose.
- Keep each diagram focused on one concept and place it near the section it explains.
- Use fenced `mermaid` blocks so diagrams stay version-controllable and render on GitHub-compatible surfaces.
- If a diagram would become large or noisy, split it into smaller diagrams or keep the explanation textual.
- Do not default to flowcharts automatically. Choose the Mermaid diagram type by the concept:
  - `flowchart` for architecture, control flow, graph/node flow, pipelines, and decision trees.
  - `sequenceDiagram` for request/response timelines, streaming flows, auth/email handshakes, and service interactions over time.
  - `stateDiagram-v2` for lifecycle states such as conversation runs, ingestion jobs, auth tokens, or deployment phases.
  - `erDiagram` for database tables, ownership relationships, and persistence models.
  - `classDiagram` for Python contracts, dataclasses, service interfaces, and package-level type relationships.
- Prefer `flowchart TD` / `flowchart LR` for new flowcharts, with quoted labels when node text includes spaces, punctuation, underscores, or implementation names that may confuse Markdown renderers.

When behavior changes, update:

- `README.md` and `README.ko.md` for user-facing setup and examples.
- `docs/learning/` when the content supports the owner's learning path; use `docs/learning/project-notes/` for focused my-agents project notes and `docs/product-chat-service/` for service architecture docs.
- `.env.example` for safe env knobs.
- tests for the behavior contract.
- this `AGENTS.md` if project constraints or architecture conventions change.

## Completion criteria for future agents

A change is complete only when:

- the requested behavior is implemented;
- tests cover the important path without real credentials;
- lint and format checks pass;
- Korean and English README/env docs are accurate if setup changed;
- learning notes are updated when the change introduces new concepts or abstractions;
- no secrets are exposed;
- no frontend or non-OpenAI provider scope was added accidentally.

Conversation summaries are derived Product DB records, not long-term memory consent or a new
checkpointer thread scope. Keep context compaction activity metadata-only and preserve original
message/run/source links. Jev must not receive summary or file-note channels. See
`docs/product-chat-service/36-conversation-continuity.md`.

Session decision evidence is private run-owned Product DB data, separate from metadata-only
input manifests. Capture after final packing, recall only earlier completed turns with current
source authorization, and distinguish supplied inputs from reported or inferred rationale.
Never checkpoint recalled excerpts, send them to Jev, or expose them in run APIs/events.
See `docs/product-chat-service/36-conversation-continuity.md#session-evidence-for-earlier-decisions`.
