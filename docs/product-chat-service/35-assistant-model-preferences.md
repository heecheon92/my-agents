# Assistant model preferences

[한국어](./35-assistant-model-preferences.ko.md)

## Ownership and scope

Registered users can select an assistant model from the composer or settings page. Product DB
owns the preference, so both surfaces and later authenticated sessions use one value.
`MY_AGENTS_OPENAI_MODEL` remains the deployment fallback. Saving `null` resets to that fallback.
Guests cannot save a selection. New guest runs and replays use the operator-configured
`MY_AGENTS_GUEST_ASSISTANT_MODEL` (default `gpt-6-luna`), standard mode, and its application
default effort (currently `medium`), independently of `MY_AGENTS_OPENAI_MODEL`. The backend ignores a guest preference even if a row contains one.

The preference affects ordinary assistant answer generation, including RAG and comprehensive
document answers. Temporary document-workspace attachment turns retain
`MY_AGENTS_DOCUMENT_WORKSPACE_MODEL`. Source-selection decisions, the internal RAG selector,
metadata enrichment, and embeddings retain their own server-owned configuration.

## API contract

All endpoints require authentication and the existing active-account/session checks.

- `GET /capabilities/assistant-models` returns `customizable`, `default_model`, and `models`.
  Each model has `id`, `name`, `default_reasoning_effort`, and `pro_supported`.
- `GET /assistant/preferences` returns `customizable`, `default_model`, nullable `selected_model`,
  and `effective_model`. A guest has `customizable=false`, `selected_model=null`, and the configured guest model
  (default `gpt-6-luna`) as both `default_model` and `effective_model`.
- `PATCH /assistant/preferences` accepts exactly `{"assistant_model": "gpt-6.2-sol"}` or
  `{"assistant_model": null}`. The field is required; unknown fields and model IDs produce 422.
  Guests receive 403 `permission_denied`. The update targets only the authenticated user.
- `GET /capabilities/reasoning` uses the registered user's effective selected chat model.
  Its schema and seven public effort choices remain unchanged. Refetch it after changing model.

The API-supported catalog is exactly:

`gpt-6-luna`, `gpt-6.2-sol`, `gpt-6.2-astra`.

`gpt-5.6-luna`, `gpt-5.6-sol`, `gpt-6-sol`, `gpt-6.1-sol`, and `gpt-6-astra` were removed on
2026-11-21 and now produce 422; see
[the retirement section](#2026-11-21-retirement-of-earlier-model-versions).

`EXPOSED_ASSISTANT_MODELS` must be a subset of `SUPPORTED_ASSISTANT_MODELS`; module loading
fails early for any unsupported exposed ID. It separately controls the `models` array served to the frontend:
`gpt-6.2-sol`, `gpt-6-luna`, `gpt-6.2-astra`, in that order. The exposed list currently equals
the supported catalog, so the frontend offers every API-accepted ID. The two lists stay separate
constants: visibility is a presentation policy, not an authorization boundary, and hiding a
supported model later must not reset or reject its saved preference.
The picker must still work when its current/default model is outside the advertised list,
without adding that model as a selectable option or treating a saved preference as a reset.
Default/current model IDs in preference metadata remain truthful. `null` still resets to the
actual deployment fallback, which may be an unadvertised model.

This is an application catalog, not account-specific provider access discovery. API credentials
and model access remain deployment prerequisites. Other operator-configured model IDs may still
serve as the deployment fallback; users cannot save arbitrary provider strings. A saved preference
that is no longer in the catalog falls back to the deployment model without rewriting the row.

Model IDs are public choices on this surface. This does not expose credentials, other users'
preferences, provider traces, or internal model inventory.

## Default effort and lifecycle

`my_agents/model_defaults.py` contains editable application default efforts. The GPT-6 Luna seed is
`medium` from its official model documentation. The GPT-6.2 Sol and GPT-6.2 Astra pages name no
default, so both use the application `medium` seed.
Recommendations do not enforce application policy. Explicit registered reasoning choices and
replay inheritance remain available. GPT-6.2 Sol and GPT-6.2 Astra map `none`/`minimal` to `low`
because their official pages state that the API rejects effort `none`; GPT-6 Luna maps
`minimal` to `low` and preserves `none`.

```mermaid
sequenceDiagram
    participant User
    participant API
    participant DB as Product DB
    participant Graph
    participant Provider
    User->>API: PATCH assistant/preferences
    API->>DB: Save authenticated user's model preference
    User->>API: Start run or replay
    API->>DB: Read preference and admit run with pinned assistant_model
    API->>Graph: Runtime context with pinned model and effective reasoning
    Graph->>Provider: Get provider cached for this model
    Provider-->>User: Answer using selected model
    Note over API,DB: Preference changes affect subsequent runs
    User->>API: Resume waiting run
    API->>Graph: Original run's pinned model
```

Sync, stream, and replay resolve the current saved preference before admission. Changing a model
does not change the transcript or an existing run. Replay continues the existing transcript
replacement behavior and creates its replacement run using the current preference. HITL resume
uses the admitted run's model even after preference or deployment-default changes.

Run results, waiting/detail responses, summaries, and `run_started` expose nullable
`assistant_model`, the configured model ID actually used for that run's answer surface. Legacy
rows/events remain `null`; they are not backfilled with a guessed model. A legacy unpinned resume
uses the deployment fallback. The model ID is runtime context, not an ORM object in a checkpoint.
Provider instances are cached by model; no global Settings mutation switches users' requests.
The system prompt's model identity and request model are derived from the same selected settings.

## Migration and verification

Migration `20260930_0035` adds nullable `users.assistant_model_preference` and
`agent_runs.assistant_model`. Apply it before starting the updated application against an existing
database using the [migration runbook](./14-render-migration-and-rollback-notes.md).
Rollback drops these new columns and their preference/model-provenance data.

Offline coverage includes authenticated access, guest enforcement, catalog validation, user
isolation, reset, model defaults, run/event metadata for each supported model, replay, streaming, resume pinning,
provider cache/identity isolation, and SQLite upgrade/downgrade plus PostgreSQL offline SQL.
Live provider access, model quality, and deployment rollout need separate verification.

Verification on 2026-09-30: backend 745 passed / 13 skipped; Ruff lint/format passed. Claude
verified the frontend's served OpenAPI/Zod contracts and authenticated real-BFF flows against an
isolated deterministic backend. Frontend lint/typecheck/build and 388 unit tests passed; 17 targeted
browser tests passed. Full browser suite: 202 passed, 2 skipped, and 2 failures also reproduced on
clean develop (workspace file drop and transcript autoscroll). Temporary servers were stopped;
Implementation is tracked on develop. These checks do not establish live OpenAI access or model quality.

Exposed-catalog refinement: backend 747 passed / 13 skipped; lint/format passed. Claude reported
390 frontend unit tests and 21 targeted browser tests passing, plus typecheck/build. Existing
unexposed preferences/default reset are covered; no new migration or forced model change.

## Automatic file recall and admission

Conversation continuity captures the requested ordinary model and workspace model at admission. The actual `assistant_model` may remain unknown until file access is resolved; `run_model_resolved` publishes the selected execution model. A later original-file request uses the separate pinned workspace model, while discussion from retained notes uses the ordinary model. See [continuity](./36-conversation-continuity.md).


Guest model policy (2026-10-03): `MY_AGENTS_GUEST_ASSISTANT_MODEL` defaults to `gpt-6-luna`.
It accepts the three IDs in `SUPPORTED_ASSISTANT_MODELS`, including any supported model hidden from
the picker; blank or unsupported values fail settings validation. Omit it to use the application
default `DEFAULT_GUEST_ASSISTANT_MODEL`. Restart the backend after changing the environment.
Changing the registered-user fallback or a stored guest preference does not change guest routing.
Already-admitted runs retain their persisted model on resume; historical run records are not
rewritten. No migration is required. Registered preferences, workspace models, summarization,
routing, metadata, and embeddings retain their existing selection rules. GPT-6 Luna supports the
existing Responses API and medium effort ([official model documentation](https://developers.openai.com/api/docs/models/gpt-6-luna)).

## 2026-11-21 retirement of earlier model versions

`gpt-5.6-luna`, `gpt-5.6-sol`, `gpt-6-sol`, `gpt-6.1-sol`, and `gpt-6-astra` are no longer in the
catalog. Each model line now has one entry, its latest version: `gpt-6-luna` (OpenAI lists no
later Luna), `gpt-6.2-sol`, and `gpt-6.2-astra`. The earlier sections of this document describe
the resulting contract. The verification paragraphs above are dated records of the earlier
six-model catalog and are not rewritten.

What changes for a caller:

- `PATCH /assistant/preferences` and `PATCH /summarization/preferences` reject the five retired
  IDs with 422.
- No OpenAPI path changed, but the model-ID enum values did. The separate frontend must refetch
  `GET /capabilities/assistant-models` rather than rely on a stored list; no frontend change is
  part of this work.

What changes for an operator:

- A deployment whose environment still sets `MY_AGENTS_GUEST_ASSISTANT_MODEL` to a retired ID
  fails settings validation at startup. Change or remove the variable before rollout.
- `MY_AGENTS_OPENAI_MODEL` and `MY_AGENTS_DOCUMENT_WORKSPACE_MODEL` overrides keep working with
  any provider ID, including a retired one. Their code defaults changed from `gpt-5.6-sol` to
  `gpt-6.2-sol`, so a deployment that sets neither variable moves to GPT-6.2 Sol.
- The fixed internal RAG tool-selection model is now `gpt-6-luna` (was `gpt-5.6-luna`), still
  standard mode and low effort. The guest default stays `gpt-6-luna`.

Migration `20261121_0044` rewrites saved `users.assistant_model_preference` and
`users.summarization_model_preference` values:

| Saved value | Rewritten to |
| --- | --- |
| `gpt-5.6-luna` | `gpt-6-luna` |
| `gpt-5.6-sol`, `gpt-6-sol`, `gpt-6.1-sol` | `gpt-6.2-sol` |
| `gpt-6-astra` | `gpt-6.2-astra` |

Apply it before starting the updated application against an existing database, using the
[migration runbook](./14-render-migration-and-rollback-notes.md). A retired value left in a row
is not rejected at run time; it is treated as unset and the server default applies, so the user
would silently lose the saved choice instead of moving to its successor. The downgrade is a
no-op: several retired IDs share one successor, so the original choice cannot be recovered.

What does not change:

- Historical `agent_runs.assistant_model` values are not rewritten. An already-admitted waiting
  run resumes on its pinned model ID, including a retired one.
- `my_agents/reasoning.py` keeps compatibility handling for GPT-5.6, GPT-6, GPT-6.1 Sol, and
  GPT-6 Astra IDs only because an operator environment value or an already-admitted pinned run
  may still carry one.

Standard/pro mode is treated as supported for both GPT-6.2 models, carried over from their
predecessors. This is an application assumption: the official
[GPT-6.2 Sol](https://developers.openai.com/api/docs/models/gpt-6.2-sol) and
[GPT-6.2 Astra](https://developers.openai.com/api/docs/models/gpt-6.2-astra) pages do not confirm
pro mode.

Not verified: no hosted migration, deployment, or live provider call has been made, so account
access to the two GPT-6.2 models and their live behavior are unconfirmed.
