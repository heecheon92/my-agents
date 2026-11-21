# general_assistant agent

[한국어](./README.ko.md) | English

`general_assistant` is the default LangGraph assistant/controller in this repository. It classifies the user's message into a route label, decides whether private knowledge-base retrieval should run, optionally calls the RAG Agent inside the graph for focused or explicit comprehensive document context, recalls opt-in memory, and then lets the selected response node compose a reply through the shared response provider.

## Current role

- `build_graph()` is the retrieval-enabled product graph used by conversation runs.
- `build_legacy_chat_graph()` is the no-KB graph used by legacy FastAPI `/assistant/chat` and the terminal CLI.
- In product conversation runs it acts as the top-level controller and uses `decide_retrieval_source` before calling the `rag_agent` retrieval runtime through `retrieve_rag_context`.
- After private-knowledge delegation, the RAG Agent's Jev planner chooses focused chunk search or comprehensive document read; deterministic mode and provider failures retain the same local fallback. Comprehensive choices route through `resolve_full_document_target -> prepare_full_document_read -> retrieve_memory -> respond_full_document`.
- Route labels are metadata for choosing response behavior.
- Route labels are paired with `AgentCapability` metadata so replies can honestly reflect available tools, data sources, and side effects.
- Current route-specific response nodes do not mean separate hosted specialist agents executed.
- OpenAI reply generation goes through `langchain-openai` `ChatOpenAI`.
- The always-present responder system prompt identifies the assistant as part of
  `my-agents` at `https://my-agents.dev`; changing product facts still come from
  authorized context instead of being guessed or frozen into that identity prompt.
- deterministic mode remains available for tests and offline smoke checks.

## File structure

| File | Responsibility |
| --- | --- |
| `graph.py` | LangGraph `StateGraph`, RAG/memory/response nodes, conditional routing, graph state definition |
| `classifier.py` | Reads LangChain messages and produces deterministic `RouteDecision` values |
| `retrieval_gate.py` | Thin deterministic/Jev source-selection gate that decides whether to run private KB retrieval or bypass to general/web answering |
| `rag_retrieval.py` | Graph-owned RAG Agent invocation and full-document target/read preparation nodes; converts RAG results into checkpoint-safe assistant state and decides halt behavior |
| `memory_recall.py` | Graph-owned memory recall node helpers and source-conflict detection |
| `context.py` | Assembles explicit provider source context from Product DB conversation messages, authorized document context, stored memory context, and material source conflicts |
| `responders.py` | deterministic/OpenAI response providers, OpenAI call boundary, future hosted tool policy location |
| `__init__.py` | Package boundary |

## Graph flow

```mermaid
flowchart TD
    Start([START]) --> Classify["classify_request"]
    Classify --> SourceGate["decide_retrieval_source"]
    SourceGate -->|knowledge_base| RAGChoice{"RAG Agent Jev tool choice"}
    RAGChoice -->|search_authorized_chunks| RAG["retrieve_rag_context\ncall RAG Agent runtime"]
    RAGChoice -->|read comprehensively| FullTarget["resolve_full_document_target"]
    SourceGate -->|bypass| SkipRAG["skip_rag_context\nexplicit no_retrieval result"]
    FullTarget -->|one authorized document| FullPrepare["prepare_full_document_read\ncompact coverage + chunk IDs"]
    FullTarget -->|ambiguous + HITL| Select["prepare/request document_selection"]
    Select --> FullTarget
    FullTarget -->|unavailable| End
    RAG --> Halt{"clarification or\ninsufficient evidence?"}
    SkipRAG --> Halt
    Halt -->|yes| End([END])
    Halt -->|no| Memory["retrieve_memory"]
    FullPrepare --> Memory
    Memory --> Route{"route label"}
    Route -->|general_assistant| General["respond_general"]
    Route -->|research_helper| Research["respond_research"]
    Route -->|comprehensive document| FullResponse["respond_full_document\nre-read authorized range"]
    General --> Provider["response provider"]
    Research --> Provider
    FullResponse --> Provider
    Provider --> End
```

## Route label meaning

| Label | Current meaning |
| --- | --- |
| `general_assistant` | General requests, organization, learning/planning/career help, practical next-step suggestions |
| `research_helper` | Research questions, source discovery, source-oriented answer direction |

## Capability metadata

`my_agents/agents/capabilities.py` records the route capability name, purpose, tools, data sources, and side effects. The graph attaches this metadata after classification, and `responders.py` includes it in deterministic replies and OpenAI prompts.

This keeps the API honest: OpenAI mode may expose hosted `web_search` to both `general_assistant` and `research_helper`, while the assistant still must not claim task-database or external project-management side effects.

## Relationship to the product service layer

The `general_assistant` folder owns the graph/classifier/RAG invocation/memory recall/responder boundary. Auth, group/document permissions, server-owned conversations, knowledge ingestion, source selection, citations, and agent-event persistence are owned by service-layer modules such as `my_agents/api/`, `my_agents/knowledge/`, and `my_agents/conversations/`.

Product conversation runs pass a DB-backed `SqlAlchemyRagAgentRuntime` and resolved `KnowledgeBaseSelectionContext` through LangGraph runtime context. Before writing prose, `general_assistant` runs its broad source-selection gate. If that gate delegates to `knowledge_base`, the RAG-owned Jev planner chooses a typed focused or comprehensive operation; `general_assistant` routes the compact choice without owning retrieval policy or authorization. The RAG Agent is the public retrieval boundary and ContextForge is the internal focused-retrieval engine. If the source gate selects `bypass`, the graph still emits an explicit `no_retrieval` result. If the RAG result is `clarification_required`, the graph continues to visible clarification composition while the API persists the structured contract. Required retrieval with insufficient evidence stops before answer nodes; otherwise the graph recalls memory and the shared Sol response provider composes the final answer.

The comprehensive branch is narrower than ordinary retrieval. Jev selects it for explicit or clearly implied exhaustive document work, including a named document plus “without missing anything,” while a normal “Summarize this document” stays focused. The deterministic fallback composes the same decision from document reference, exhaustive-coverage language, and a task verb. The branch resolves exactly one currently authorized user-controllable document by resumed selection, sole eligible target, or unique title/filename match. Ambiguity reuses the existing typed document-selection interrupt. Ambient system documents are excluded from target resolution, options, resume values, and range reads.

`prepare_full_document_read` validates coverage and overlapping citation chunks but writes no raw document body to state. For normalized extracted text at or below `MY_AGENTS_FULL_DOCUMENT_MAX_CHARS` (24,000 by default), coverage is `complete`. Larger documents currently prepare only `[0, MY_AGENTS_FULL_DOCUMENT_RANGE_CHARS)` (12,000 characters by default), coverage is `partial`, and the response begins with an unavoidable localized partial-review notice. After memory recall, `respond_full_document` revalidates and re-reads that same range inside the node, calls the provider with LangSmith tracing disabled, and returns only the reply. A changed, deleted, or newly unauthorized document falls back to safe insufficient evidence instead of silently choosing a different source.

The authorized document context may include ambient system/project knowledge. It is internal retrieval context, not user memory or a user-visible source: system chunks keep only their snippet when entering provider context, and the prompt forbids inferring or disclosing omitted provenance. The source-selection gate is latest-turn-first but multi-turn-aware: explicit latest-turn instructions such as “do not use saved docs” or “use my uploaded document” win, while follow-up-like turns can inherit recent web/current intent and bypass private KB retrieval when they do not introduce a new document/KB need. The memory node receives a runtime-only `MemoryRuntime` adapter through LangGraph `context`, searches active user-scoped memory after opt-in/governance filtering, and writes compact `memory_context` plus `source_conflicts` into graph state. Provider prompt construction goes through an explicit `SourceContextBundle`: recent Product DB conversation messages, opt-in stored memory, authorized document context, and material source conflicts are separate channels instead of an implicit hidden message slice. Permission decisions remain inside RetrievalService/ContextForge/API layers; memory governance remains under `my_agents/memory/`.

```mermaid
sequenceDiagram
    participant RunAPI as conversation run API
    participant Graph as general_assistant graph
    participant Gate as source-selection gate
    participant RAG as RAG Agent runtime
    participant Retrieval as ContextForge / RetrievalService
    participant Memory as MemoryRuntime
    participant Provider as response provider
    participant Events as citations / events

    RunAPI->>Graph: messages + runtime context(user, KB selection, RAG runtime, memory runtime)
    Graph->>Graph: classify_request
    Graph->>Gate: decide_retrieval_source
    alt knowledge_base
        Gate-->>Graph: run RAG retrieval
        Graph->>RAG: retrieve_rag_context
        RAG->>Retrieval: delegated permission-first retrieval
        Retrieval-->>RAG: authorized context + redacted evidence
        RAG-->>Graph: retrieval route, answer mode, retrieved_context
    else bypass
        Gate-->>Graph: skip private KB retrieval
        Graph-->>Graph: explicit no_retrieval RAG result
    end
    alt clarification required
        Graph->>Memory: retrieve_memory
        Memory-->>Graph: memory_context + source_conflicts
        Graph->>Provider: compose visible clarification
        Provider-->>Graph: clarification reply
        Graph-->>RunAPI: reply + clarification state
        RunAPI->>Events: persist retrieval event + clarification contract
    else insufficient evidence
        Graph-->>RunAPI: halt before answer node
        RunAPI->>Events: persist retrieval event + safe terminal state
    else answerable
        Graph->>Memory: retrieve_memory
        Memory-->>Graph: memory_context + source_conflicts
        Graph->>Provider: compose with explicit source channels
        Provider-->>Graph: reply
        Graph-->>RunAPI: reply + graph state
        RunAPI->>Events: persist citations, trace, grounding result
    end
```

This separation matters for the product: LangGraph shows assistant control flow, the RAG Agent shows the assistant-callable retrieval boundary, and ContextForge/RetrievalService/API layers show production auth, permission, and provenance boundaries. Ingestion (upload/parse/chunk/embed) remains a separate pipeline from retrieval routing.

## Conversation and source context assembly

`context.py` keeps provider context selection explicit. Product conversation runs load the server-owned SQL transcript before graph invocation, but the provider receives a bounded recent conversation window through `SourceContextBundle` rather than directly depending on a hidden `messages[-6:]` slice in prompt construction.

Current channels are:

| Channel | Current source | Notes |
| --- | --- | --- |
| recent conversation | Product DB transcript passed into graph state | Product DB remains the visible transcript source of truth |
| authorized documents | graph-owned focused retrieval or explicit comprehensive-document calls into the RAG Agent runtime | Focused retrieval supplies prompt-safe compact context. Comprehensive retrieval supplies one revalidated personal/group extracted-text range only inside the response node; ambient system documents cannot enter that path. |
| stored memory | graph-owned `retrieve_memory` node using runtime `MemoryRuntime` | Disabled, sensitive, stale, inactive, deleted, invalid stable-preference-shaped, and query-irrelevant non-preference memories are excluded by the current Product DB-backed adapter |
| material conflicts | graph-owned `source_conflicts` from `memory_recall.py` | Recent conversation is preferred over conflicting stored memory; authorized documents are preferred for document-grounded claims |

The memory service lives outside this agent folder under `my_agents/memory/` and `my_agents/api/memories.py`. Public memory writes do not accept client-asserted provenance IDs; service-owned paths must provide provenance when they create document-derived memories. The agent graph owns recall orchestration, but persistence/governance still stays behind `MemoryRuntime`; graph state receives only serialized active memory context and conflict metadata, with memory/document snippets encoded as untrusted JSON prompt data. Replay/regeneration uses current active memory context rather than historical memory content. Completed and failed runs can retain an internal redacted memory-source audit snapshot, but frontend-visible run events expose only memory counts/categories/provenance types.

See [`docs/product-chat-service/19-langgraph-native-memory-migration.md`](../../../docs/product-chat-service/19-langgraph-native-memory-migration.md) for the LangGraph-native memory migration. The optional production graph now compiles with PostgresSaver using `run_id` as its thread boundary and with PostgresStore as a governed memory-search projection. Checkpoints retain only bounded, serializable execution state while a run waits for document selection; Product DB remains the transcript, run, citation, permission, and memory-governance source of truth.

When document-selection HITL is enabled, `clarification_required` routes through `prepare_document_selection -> request_document_selection`. V2 resolves unique exact filenames automatically, otherwise exposes at most five ranked authorized metadata candidates. A `refine` answer supplies one private one-line filename clue and loops on the same run; two unresolved attempts unlock explicit broad browsing. Each attempt has a fresh UUID but preserves the original expiry and KB scope. Selection revalidates current authorization before normal retrieval. Already-waiting V1 checkpoints keep their legacy resume shape. Runtime DB sessions, provider clients, ORM models, raw refinement text, and document-workspace adapters are never checkpointed or persisted as transcript content.

The comprehensive branch introduced checkpoint V2; conversation continuity now uses the compatibility marker `general-assistant-checkpoint-v3`. Only compact document IDs, offsets, coverage, retrieval snapshots, and the internal next cursor may be checkpointed; raw extracted text must not be. Waiting runs created with an older graph version cannot resume after rollout and should be drained or cancelled before deployment; the existing version-mismatch path otherwise fails them safely.

The public waiting payload and its typed resume answer use the versioned, protocol-neutral contract in [`docs/product-chat-service/27-agent-frontend-interaction-contract.md`](../../../docs/product-chat-service/27-agent-frontend-interaction-contract.md). Add future user-input states through that semantic interaction boundary; graph nodes must not prescribe frontend components or layout.

The streamed resume transport claims the waiting run before opening SSE, emits `run_resumed` as its first event, and resumes the checkpoint with LangGraph `messages` plus `updates` streaming. Retrieval and graph progress therefore arrive before live answer deltas, and cancellation is checked between stream steps. The sync resume endpoint reuses the same authorization and atomic-claim helper but keeps its ordinary completed response.

Document-selection options include only user-controllable personal/group documents. Ambient system knowledge remains automatically injected internal context, never a visible or selectable source, and the resume boundary rejects a system document ID even if a client submits one directly.

## Where to add OpenAI hosted tools

General-answer OpenAI Responses API tools such as `web_search` belong at the **OpenAI provider boundary in `responders.py`, not directly inside graph nodes**. Full-document retrieval is an application-executed typed graph path, not a hosted provider tool. A run with selected temporary files is the deliberate provider exception: it receives `document_workspace_runtime` through LangGraph runtime context, and the final response node invokes the isolated document-workspace adapter. That adapter is needed because `ChatOpenAI` does not yet expose the required Files, Containers, Hosted Shell, and Skills surfaces.

The same runtime context carries the run's persisted effective `reasoning_mode` and `reasoning_effort` into the final response node. Ordinary answers pass them through `ChatOpenAI.stream(..., reasoning={...})`; the provider aggregates those same chunks into the final graph result while LangGraph forwards them as live message events. Attachment answers pass the same values to the document-workspace Responses API adapter and remain buffered. The source-selection gate uses the server-owned decision provider; user reasoning preferences do not affect Jev decisions. Guest override enforcement and `pro` model-support validation happen at the API boundary before graph execution.

When reasoning is enabled, both final-response paths request the provider's `summary="auto"` output and keep its bounded `summary_text` separate as `answer_synthesis_summary`. The graph never concatenates it into `reply`; the conversation boundary persists and serves it through the dedicated reasoning-summary contract.

Ordinary model streaming has one source of truth: each `AIMessageChunk` is visible to LangGraph's `messages` stream mode and is also added into one final message for reply and reasoning-summary extraction. The provider never issues a second completion call. Deterministic and full-document paths keep their documented fallback/buffering behavior.

Reasons:

- `graph.py` can stay focused on route decisions, RAG/memory orchestration, and flow control.
- Nodes such as `respond_general` and `respond_research` do not need to know provider-specific details.
- OpenAI-specific behavior stays inside `OpenAIResponseProvider`, making replacement and testing easier.
- route-specific tool policy can be tested in one place.
- Attachment turns bypass private-KB retrieval unless the client explicitly selects KBs, making the temporary attachments the turn's source while still allowing permission-filtered RAG context when deliberately requested.

## Web search policy

OpenAI mode binds hosted `web_search` at the provider boundary for both response routes. The app does not use language-specific keyword heuristics to decide whether a general-assistant request needs the web; multilingual and multi-turn intent detection is left to the model after the tool is exposed.

| Route | Default web search policy |
| --- | --- |
| `general_assistant` | Tool is available; provider prompt tells the model to call it only for current/recent/web-backed/source-backed/externally verifiable requests, including follow-ups that inherit the same source need |
| `research_helper` | Tool is available by default |

Tool binding currently does not change the API response schema. Add citations and tool metadata to `ChatResponse` only after confirming the real response shape.

## Change checklist

- If graph flow changes, check `tests/test_graph.py`.
- If the RAG retrieval boundary changes, check `tests/test_conversations_api.py`, `tests/test_permission_aware_rag.py`, and `tests/test_rag_agent_contracts.py`.
- If comprehensive intent, target resolution, coverage, replay, or checkpoint safety changes, check `tests/test_full_document_retrieval.py` and `tests/test_settings.py`.
- If routing keywords change, check `tests/test_classifier.py` and representative prompt fixtures.
- If response provider behavior changes, check `tests/test_responders.py`.
- OpenAI mode must remain testable without a real API key.
- When updating this README, update [`README.md`](./README.ko.md) and this English file together.

## Jev decision configuration

Source selection, focused/comprehensive retrieval selection, and ContextForge intent use `typesafe/jev-1.13` through OpenRouter by default. Set `OPENROUTER_API_KEY` locally. `MY_AGENTS_DECISION_PROVIDER=deterministic` uses local rules; `openai` restores the previous source/tool models and local ContextForge intent. `MY_AGENTS_RESPONSE_MODE=deterministic` always disables provider decisions. Missing credentials, invalid output, and provider errors fall back to local rules. Requests use a 10-second timeout without retries (`MY_AGENTS_JEV_TIMEOUT_SECONDS`). Routing decisions send only bounded recent conversation text and source-selection counts/mode; credentials and responses are not checkpointed. Answer generation and metadata enrichment remain OpenAI-backed. Confidence is not an authorization signal; no uncalibrated confidence threshold is imposed. See `tests/test_jev_decisions.py`.

GPT-6.2 Sol and GPT-6.2 Astra are treated as supporting standard/pro reasoning; this is an application assumption carried over from their predecessors, not confirmed by their official model pages. `minimal` resolves to `low` for supported models; GPT-6.2 Sol and GPT-6.2 Astra also resolve `none` to `low` before persistence and provider calls, including replay inheritance. Public effort choices stay frozen. Omitted effort and guest effort come from the selected surface model's application-owned defaults in `my_agents/model_defaults.py` (currently `medium` for all three API-supported models); the reasoning-effort environment override is retired. Registered per-run overrides remain available. The internal RAG tool selector (fixed `gpt-6-luna`) retains its explicit standard/low workload policy.

When asked which model they are interacting with, the assistant is instructed to disclose its configured model ID. The ordinary chat system prompt includes the resolved run model from the same settings used for API requests. A saved registered preference applies to the next admitted run without a restart; `MY_AGENTS_OPENAI_MODEL` is the deployment fallback. The value describes the configured model ID, not a provider-resolved snapshot.

Ordinary assistant answers use a warm, approachable tone and explain useful context. Simple questions stay brief; learning and complex questions receive appropriate detail. The server default is `MY_AGENTS_OPENAI_VERBOSITY=medium` (`low`/`high` remain configurable); existing environment overrides still win. The output-token budget is unchanged. Per-user style controls are proposed, not implemented.

## Registered assistant model selection

Product DB owns the user's assistant preference. `MY_AGENTS_OPENAI_MODEL` is the fallback;
guests independently use `MY_AGENTS_GUEST_ASSISTANT_MODEL` (default `gpt-6-luna`) for new runs and replays. Only operators can configure this setting; a restart applies changes. Run admission persists `assistant_model`; runtime context passes it
to the response node, which obtains a provider cached by model without mutating global Settings.
The selected request model and identity prompt use the same settings. Sync/stream/replay use
current preference, while resume keeps the original pinned model. Document-workspace and
internal decision/embedding/metadata models remain separately configured.
See the [contract](../../../docs/product-chat-service/35-assistant-model-preferences.md).

The backend advertises `gpt-6.2-sol`, `gpt-6-luna`, and `gpt-6.2-astra` to model pickers; these
three are also the complete API-supported catalog. `gpt-5.6-luna`, `gpt-5.6-sol`, `gpt-6-sol`,
`gpt-6.1-sol`, and `gpt-6-astra` were retired on 2026-11-21 and are rejected as preferences;
migration `20261121_0044` moves saved ones to the latest version of the same model line.
`MY_AGENTS_OPENAI_MODEL` and the workspace model default to `gpt-6.2-sol`; an operator override
may still name any provider ID.

Temporary workspace turns also accept static JPEG/PNG/WebP/GIF images. The workspace adapter
routes validated image file IDs as `input_image` (`detail=high`), documents as `input_file`,
and keeps original bytes in expiring user_data files plus the network-disabled container.
These inputs are for analysis; image output certification is not added. See the
[image attachment contract](../../../docs/product-chat-service/25-openai-document-workspace.md#image-attachments).

## Conversation continuity

The conversation boundary supplies recent verbatim messages, a versioned prefix summary and
permission-safe historical facts under shared text budgets. The graph no longer slices that input
to six messages. `resolve_attachments` precedes KB routing; ambiguous registered-user file references
use a run-scoped V2 `attachment_selection` interrupt. The runtime can reopen specific originals or
use conversation notes; user model choices and the workspace model remain separate. Summarization
uses `ChatOpenAI`, defaults to GPT-6 Luna, and has its own registered preference. Provider summaries
and context delivery metadata remain separate from reply text and public reasoning summaries.
Guest continuity is text-only. See [the contract](../../../docs/product-chat-service/36-conversation-continuity.md).

ContextForge reranking separately defaults to `MY_AGENTS_RERANKER_MODE=jev`. It sends only
the query and bounded authorized excerpts to the same Decisions API, with synthetic candidate IDs.
It never sends summary, file-note, or memory channels. Routing-provider selection does not change
this mode. Any failed batch preserves the entire fused shortlist; offline response mode suppresses
Jev calls. See the [reranking contract](../../../docs/product-chat-service/37-jev-evidence-reranking.md).

## Model-aware final text budgets

The final rendered prompt uses the selected answer model's tokenizer when a supported, verified
local cache is available. Unknown mappings/cache misses use an explicit conservative UTF-8 byte
fallback; another model's tokenizer is not silently substituted. Optional context is reduced before
the current question, and the final incomplete-context disclosure is included in the budget.
Internal delivery metadata records model, counting method, and rendered-text-only scope. Native
attachments and provider tool processing remain outside this estimate. Document-workspace answers
apply the same policy independently using their workspace model.

## Document retrieval preferences

Product runs pin the registered user's `document_retrieval_priority` at admission and retain it
on resume. `automatic` uses the existing source gate; `always` requests authorized document
retrieval; `on_request` searches for explicit document requests or an explicitly selected KB scope.
Current no-document instructions take precedence, and attachment-specific routing remains intact.
Guest runs use `automatic`. See the [preference and file contract](../../../docs/product-chat-service/44-private-document-files-and-preferences.md).

## Session evidence at the answer boundary

A runtime-only `SessionEvidenceRuntime` recalls source-linked earlier inputs and explicit prior
claims immediately before composition. `ResponseComposition.session_evidence` carries private
post-budget document input data to that adapter without putting it into graph updates or
checkpoints. Only completed earlier turns from the same owner/conversation are eligible; source
permissions, replay boundaries, and token limits apply. Jev receives no additional context.
Records establish what was supplied, not the model's private thoughts or whether it used a fact.
See the [continuity contract](../../../docs/product-chat-service/36-conversation-continuity.md#session-evidence-for-earlier-decisions)
and `tests/test_session_evidence.py`.
