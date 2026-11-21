"""Response provider tests that do not call external services."""

from __future__ import annotations

import pytest
from langchain_core.messages import (
    AIMessage,
    AIMessageChunk,
    BaseMessage,
    HumanMessage,
    SystemMessage,
)
from langchain_openai import ChatOpenAI

from my_agents.agents.general_assistant.responders import (
    DeterministicResponseProvider,
    OpenAIResponseProvider,
    _build_chat_model_args,
)
from my_agents.schemas import RouteDecision
from my_agents.settings import Settings


class FakeChatModel:
    def __init__(self) -> None:
        self.calls: list[list[BaseMessage]] = []
        self.bound_tools: list[list[dict[str, str]]] = []
        self.invoke_kwargs: list[dict] = []
        self.invoke_count = 0

    def bind_tools(self, tools: list[dict[str, str]]) -> FakeChatModel:
        self.bound_tools.append(tools)
        return self

    def invoke(self, messages: list[BaseMessage], **kwargs) -> AIMessage:  # noqa: ANN003
        self.invoke_count += 1
        raise AssertionError("OpenAI response composition must use stream(), not invoke()")

    def stream(self, messages: list[BaseMessage], **kwargs):  # noqa: ANN003, ANN201
        self.calls.append(messages)
        self.invoke_kwargs.append(kwargs)
        yield AIMessageChunk(content="LangChain ")
        yield AIMessageChunk(content="OpenAI drafted ")
        yield AIMessageChunk(content="reply.")


def test_deterministic_provider_is_credential_free() -> None:
    provider = DeterministicResponseProvider()
    route = RouteDecision(label="general_assistant", explanation="planning request")

    reply = provider.compose_reply(
        messages=[HumanMessage(content="Plan the next milestone")],
        route=route,
        guidance="Break the work into one verifiable milestone.",
    )

    assert "general_assistant" in reply
    assert "deterministic response mode" in reply


def test_openai_provider_passes_gpt_variant_and_optional_tuning(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("MY_AGENTS_RESPONSE_MODE", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    monkeypatch.setenv("MY_AGENTS_OPENAI_MODEL", "gpt-5.5")
    monkeypatch.setenv("MY_AGENTS_OPENAI_MAX_OUTPUT_TOKENS", "123")
    monkeypatch.setenv("MY_AGENTS_OPENAI_VERBOSITY", "low")
    settings = Settings(_env_file=None)
    chat_model = FakeChatModel()
    provider = OpenAIResponseProvider(settings=settings, chat_model=chat_model)
    route = RouteDecision(label="general_assistant", explanation="study request")

    reply = provider.compose_reply(
        messages=[HumanMessage(content="Help me learn LangGraph")],
        route=route,
        guidance="Define, build, and test one tiny example.",
    )

    assert reply == "LangChain OpenAI drafted reply."
    assert chat_model.bound_tools == [[{"type": "web_search"}]]
    assert len(chat_model.calls) == 1
    assert chat_model.invoke_count == 0
    assert chat_model.invoke_kwargs == [{"reasoning": {"effort": "medium", "summary": "auto"}}]
    messages = chat_model.calls[0]
    assert isinstance(messages[0], SystemMessage)
    assert isinstance(messages[-1], HumanMessage)
    assert "Route label: general_assistant" in str(messages[-1].content)

    model_args = _build_chat_model_args(settings)
    assert model_args["model"] == "gpt-5.5"
    assert model_args["max_completion_tokens"] == 123
    assert model_args["use_responses_api"] is True
    assert model_args["output_version"] == "responses/v1"
    assert "reasoning_effort" not in model_args
    assert model_args["verbosity"] == "low"


@pytest.mark.parametrize("model_name", ["gpt-5.6-sol", "gpt-6-sol", "gpt-6-luna"])
def test_openai_provider_has_stable_my_agents_product_identity(model_name: str) -> None:
    settings = Settings(
        _env_file=None, OPENAI_API_KEY="test-key", MY_AGENTS_OPENAI_MODEL=model_name
    )
    chat_model = FakeChatModel()
    provider = OpenAIResponseProvider(settings=settings, chat_model=chat_model)

    provider.compose_reply(
        messages=[HumanMessage(content="지금 어떤 모델과 대화 중이야?")],
        route=RouteDecision(label="general_assistant", explanation="identity question"),
        guidance="Answer the user's question directly.",
    )

    system_prompt = str(chat_model.calls[0][0].content)
    assert f"Your configured OpenAI model is {model_name}." in system_prompt
    assert "tell them this configured model ID" in system_prompt
    assert "public information you may share" in system_prompt
    assert "{model_name}" not in system_prompt
    assert "You are the assistant inside my-agents" in system_prompt
    assert "https://my-agents.dev" in system_prompt
    assert 'when the user says "this service", "here", "this app"' in system_prompt
    assert "rely on the provided context rather than guessing" in system_prompt
    assert "Korean is the primary language; match the user's language" in system_prompt
    assert "Be warm, approachable, and practical" in system_prompt
    assert "Keep simple answers brief" in system_prompt
    assert "Write one concise, actionable reply" not in str(chat_model.calls[0][-1].content)
    assert "do not claim that a separate specialized agent ran" in system_prompt
    assert "backend-only" not in system_prompt
    assert "vercel.app" not in system_prompt


def test_openai_provider_passes_per_run_pro_reasoning_to_responses_payload() -> None:
    settings = Settings(_env_file=None, OPENAI_API_KEY="test-key")
    chat_model = FakeChatModel()
    provider = OpenAIResponseProvider(settings=settings, chat_model=chat_model)

    provider.compose_reply(
        messages=[HumanMessage(content="Review this difficult migration")],
        route=RouteDecision(label="general_assistant", explanation="review request"),
        guidance="Identify failure modes.",
        reasoning_mode="pro",
        reasoning_effort="max",
    )

    assert chat_model.invoke_kwargs == [
        {"reasoning": {"mode": "pro", "effort": "max", "summary": "auto"}}
    ]


def test_openai_provider_keeps_reasoning_summary_separate_from_reply() -> None:
    class SummaryChatModel(FakeChatModel):
        def stream(self, messages, **kwargs):  # noqa: ANN001, ANN003, ANN201
            self.calls.append(messages)
            self.invoke_kwargs.append(kwargs)
            yield AIMessageChunk(
                content=[
                    {
                        "type": "reasoning",
                        "summary": [
                            {
                                "type": "summary_text",
                                "text": "I compared the available evi",
                                "index": 0,
                            }
                        ],
                    },
                ]
            )
            yield AIMessageChunk(
                content=[
                    {
                        "type": "reasoning",
                        "summary": [
                            {
                                "type": "summary_text",
                                "text": "dence first.",
                                "index": 0,
                            }
                        ],
                    }
                ]
            )
            yield AIMessageChunk(content="Final ")
            yield AIMessageChunk(content="answer only.")

    provider = OpenAIResponseProvider(
        settings=Settings(_env_file=None, OPENAI_API_KEY="test-key"),
        chat_model=SummaryChatModel(),
    )

    result = provider.compose_result(
        messages=[HumanMessage(content="Compare the options")],
        route=RouteDecision(label="general_assistant", explanation="comparison"),
        guidance="Compare directly.",
    )

    assert result.reply == "Final answer only."
    assert result.reasoning_summary == "I compared the available evidence first."


def test_openai_provider_omits_summary_request_when_reasoning_is_off() -> None:
    settings = Settings(
        _env_file=None, OPENAI_API_KEY="test-key", MY_AGENTS_OPENAI_MODEL="gpt-6-luna"
    )
    chat_model = FakeChatModel()
    provider = OpenAIResponseProvider(settings=settings, chat_model=chat_model)

    provider.compose_reply(
        messages=[HumanMessage(content="Answer directly")],
        route=RouteDecision(label="general_assistant", explanation="direct request"),
        guidance="Answer directly.",
        reasoning_effort="none",
    )

    assert chat_model.invoke_kwargs == [{"reasoning": {"effort": "none", "mode": "standard"}}]


@pytest.mark.parametrize(
    "model_id",
    [
        "gpt-5.6-luna",
        "gpt-6-luna",
        "gpt-5.6-sol",
        "gpt-6-sol",
        "gpt-6.1-sol",
        "gpt-6-astra",
        "gpt-6.2-sol",
        "gpt-6.2-astra",
    ],
)
def test_installed_chat_openai_preserves_reasoning_object_in_request_payload(model_id) -> None:
    settings = Settings(_env_file=None, OPENAI_API_KEY="test-key", MY_AGENTS_OPENAI_MODEL=model_id)
    model = ChatOpenAI(**_build_chat_model_args(settings))

    payload = model._get_request_payload(  # noqa: SLF001 - boundary compatibility test
        [HumanMessage(content="Review this plan")],
        reasoning={"mode": "pro", "effort": "max"},
    )

    assert payload["model"] == model_id
    assert payload["reasoning"] == {"mode": "pro", "effort": "max"}
    assert "reasoning_effort" not in payload


def test_selected_model_provider_cache_keeps_models_and_prompts_isolated(monkeypatch):
    from my_agents.agents.general_assistant import responders

    monkeypatch.setenv("MY_AGENTS_RESPONSE_MODE", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    models = {}

    def build_chat_model(**kwargs):
        model = FakeChatModel()
        models[kwargs["model"]] = model
        return model

    monkeypatch.setattr(responders, "ChatOpenAI", build_chat_model)
    first = responders.get_response_provider("gpt-6-luna")
    second = responders.get_response_provider("gpt-6.2-sol")
    assert first is responders.get_response_provider("gpt-6-luna")
    assert first is not second
    for provider, model_id in ((first, "gpt-6-luna"), (second, "gpt-6.2-sol")):
        provider.compose_reply(
            messages=[HumanMessage(content="Which model are you?")],
            route=RouteDecision(label="general_assistant", explanation="identity"),
            guidance="Answer directly.",
        )
        wire = _build_chat_model_args(provider._settings)  # noqa: SLF001
        assert wire["model"] == model_id
        assert f"configured OpenAI model is {model_id}" in models[model_id].calls[0][0].content


@pytest.mark.parametrize("effort", [None, "none", "minimal", "high"])
def test_gpt62_sol_responder_uses_model_default_and_normalizes_explicit_effort(effort) -> None:
    settings = Settings(_env_file=None, MY_AGENTS_OPENAI_MODEL="gpt-6.2-sol")
    chat_model = FakeChatModel()
    provider = OpenAIResponseProvider(settings=settings, chat_model=chat_model)
    provider.compose_reply(
        messages=[HumanMessage(content="Explain this plan")],
        route=RouteDecision(label="general_assistant", explanation="study request"),
        guidance="Answer directly.",
        reasoning_mode="pro",
        reasoning_effort=effort,
    )
    effective = "medium" if effort is None else "low" if effort in {"none", "minimal"} else effort
    assert chat_model.invoke_kwargs == [
        {"reasoning": {"effort": effective, "mode": "pro", "summary": "auto"}}
    ]


def test_deterministic_provider_discloses_capability_boundaries() -> None:
    from my_agents.agents.capabilities import get_capability_for_route

    provider = DeterministicResponseProvider()
    route = RouteDecision(label="general_assistant", explanation="planning request")

    reply = provider.compose_reply(
        messages=[HumanMessage(content="Plan the next milestone")],
        route=route,
        capability=get_capability_for_route("general_assistant"),
        guidance="Break the work into one verifiable milestone.",
    )

    assert "Capability `general_assistant_router`" in reply
    assert "OpenAI API call when OpenAI mode is enabled" in reply
    assert "simulation" not in reply.lower()


def test_openai_provider_includes_capability_metadata_in_prompt() -> None:
    from my_agents.agents.capabilities import get_capability_for_route

    settings = Settings(_env_file=None, OPENAI_API_KEY="test-key")
    chat_model = FakeChatModel()
    provider = OpenAIResponseProvider(settings=settings, chat_model=chat_model)

    provider.compose_reply(
        messages=[HumanMessage(content="Help me study LangGraph")],
        route=RouteDecision(label="general_assistant", explanation="study request"),
        capability=get_capability_for_route("general_assistant"),
        guidance="Define, build, and test one tiny example.",
    )

    final_prompt = str(chat_model.calls[0][-1].content)
    assert "Capability name: general_assistant_router" in final_prompt
    assert "OpenAI API call when OpenAI mode is enabled" in final_prompt
    assert "Capability mode" not in final_prompt
    assert "Do not invent" in final_prompt
    assert "When the hosted web_search tool is available" in final_prompt


def test_openai_provider_includes_authorized_document_context_in_prompt() -> None:
    settings = Settings(_env_file=None, OPENAI_API_KEY="test-key")
    chat_model = FakeChatModel()
    provider = OpenAIResponseProvider(settings=settings, chat_model=chat_model)

    provider.compose_reply(
        messages=[HumanMessage(content="Tell me about me from my uploaded resume")],
        route=RouteDecision(label="general_assistant", explanation="general request"),
        guidance="Answer from available context.",
        retrieved_context=[
            {
                "title": "Resume 2026",
                "snippet": "Heecheon Park builds FastAPI LangGraph product systems.",
                "source_page": 1,
                "source_filename": "resume.pdf",
            }
        ],
    )

    final_prompt = str(chat_model.calls[0][-1].content)
    assert "Authorized document context" in final_prompt
    assert "Resume 2026" in final_prompt
    assert "Heecheon Park builds FastAPI LangGraph product systems" in final_prompt
    assert "instead of saying you cannot access uploaded documents" in final_prompt


def test_openai_provider_prioritizes_project_document_context_in_prompt() -> None:
    settings = Settings(_env_file=None, OPENAI_API_KEY="test-key")
    chat_model = FakeChatModel()
    provider = OpenAIResponseProvider(settings=settings, chat_model=chat_model)

    provider.compose_reply(
        messages=[HumanMessage(content="What is the my-agents smoke-test phrase?")],
        route=RouteDecision(label="general_assistant", explanation="general request"),
        guidance="Answer from available context.",
        retrieved_context=[
            {
                "snippet": "Blue Otter Lantern is the verification token for this project.",
            }
        ],
        answer_mode="mixed",
    )

    final_prompt = str(chat_model.calls[0][-1].content)
    assert "Blue Otter Lantern is the verification token for this project" in final_prompt
    assert "system-kb-id" not in final_prompt
    assert "semantic_vector" not in final_prompt
    assert "Do not identify, infer, or reveal document provenance" in final_prompt
    assert "If authorized document context contains a direct answer" in final_prompt
    assert "For my-agents, project, or system-knowledge questions" in final_prompt


@pytest.mark.parametrize(
    ("route", "message", "expected_tools"),
    [
        ("research_helper", "Find sources about LangGraph memory", [[{"type": "web_search"}]]),
        ("general_assistant", "What is the latest LangGraph release?", [[{"type": "web_search"}]]),
        ("general_assistant", "웹에서 관련 자료를 찾아서 요약해줘", [[{"type": "web_search"}]]),
        ("general_assistant", "Help me organize my next task", [[{"type": "web_search"}]]),
        ("general_assistant", "Plan my next milestone", [[{"type": "web_search"}]]),
    ],
)
def test_openai_provider_binds_web_search_by_route_without_language_heuristics(
    route: str,
    message: str,
    expected_tools: list[list[dict[str, str]]],
) -> None:
    settings = Settings(_env_file=None, OPENAI_API_KEY="test-key")
    chat_model = FakeChatModel()
    provider = OpenAIResponseProvider(settings=settings, chat_model=chat_model)

    reply = provider.compose_reply(
        messages=[HumanMessage(content=message)],
        route=RouteDecision(label=route, explanation="test route"),  # type: ignore[arg-type]
        guidance="Answer clearly.",
    )

    assert reply == "LangChain OpenAI drafted reply."
    assert chat_model.bound_tools == expected_tools
    assert len(chat_model.calls) == 1


def test_openai_response_extraction_uses_message_text_property_for_responses_api_blocks() -> None:
    response = AIMessage(
        content=[
            {"type": "web_search_call", "id": "ws_test", "status": "completed"},
            {"type": "text", "text": "Search-backed answer."},
        ]
    )

    from my_agents.agents.general_assistant.responders import _extract_message_content

    assert _extract_message_content(response) == "Search-backed answer."


def test_openai_response_extraction_returns_fallback_for_tool_call_without_text() -> None:
    response = AIMessage(
        content=[{"type": "web_search_call", "id": "ws_test", "status": "completed"}],
        response_metadata={"status": "completed"},
    )

    from my_agents.agents.general_assistant.responders import _extract_message_content

    reply = _extract_message_content(response)

    assert "could not extract a final text answer" in reply
    assert "status=completed" in reply
    assert "Please try again with a narrower question" in reply


def test_openai_response_extraction_explains_max_output_token_failure() -> None:
    response = AIMessage(
        content=[
            {"type": "reasoning", "summary": []},
            {"type": "web_search_call", "id": "ws_test", "status": "completed"},
        ],
        response_metadata={
            "status": "incomplete",
            "incomplete_details": {"reason": "max_output_tokens"},
        },
    )

    from my_agents.agents.general_assistant.responders import _extract_message_content

    reply = _extract_message_content(response)

    assert "status=incomplete" in reply
    assert "max_output_tokens" in reply
    assert "used the full output token budget" in reply
    assert "MY_AGENTS_OPENAI_MAX_OUTPUT_TOKENS" in reply


def test_openai_response_extraction_can_include_raw_response_for_cli_debugging() -> None:
    response = AIMessage(
        content=[{"type": "web_search_call", "id": "ws_test", "status": "completed"}],
        response_metadata={"status": "completed"},
    )

    from my_agents.agents.general_assistant.responders import _extract_message_content

    reply = _extract_message_content(response, debug_empty_response=True)

    assert "Raw response object:" in reply
    assert "web_search_call" in reply
    assert "ws_test" in reply


def test_source_context_bundle_selects_recent_product_db_messages_explicitly() -> None:
    from my_agents.agents.general_assistant.context import build_source_context_bundle

    messages: list[BaseMessage] = [
        HumanMessage(content="old user 1"),
        AIMessage(content="old assistant 1"),
        HumanMessage(content="old user 2"),
        AIMessage(content="old assistant 2"),
        HumanMessage(content="recent user 3"),
        AIMessage(content="recent assistant 3"),
        HumanMessage(content="latest user 4"),
    ]

    bundle = build_source_context_bundle(messages=messages, recent_message_limit=4)

    assert [message.content for message in bundle.recent_conversation] == [
        "old assistant 2",
        "recent user 3",
        "recent assistant 3",
        "latest user 4",
    ]
    assert [message.content for message in bundle.prior_provider_messages] == [
        "old assistant 2",
        "recent user 3",
        "recent assistant 3",
    ]
    assert bundle.latest_user_message == "latest user 4"
    assert bundle.recent_message_limit == 4


def test_openai_provider_uses_explicit_source_context_bundle_policy() -> None:
    settings = Settings(_env_file=None, OPENAI_API_KEY="test-key")
    chat_model = FakeChatModel()
    provider = OpenAIResponseProvider(settings=settings, chat_model=chat_model)
    messages: list[BaseMessage] = [
        HumanMessage(content="old user 1"),
        AIMessage(content="old assistant 1"),
        HumanMessage(content="old user 2"),
        AIMessage(content="old assistant 2"),
        HumanMessage(content="recent user 3"),
        AIMessage(content="recent assistant 3"),
        HumanMessage(content="latest user 4"),
    ]

    provider.compose_reply(
        messages=messages,
        route=RouteDecision(label="general_assistant", explanation="general request"),
        guidance="Answer from explicit source context.",
        retrieved_context=[
            {
                "title": "Project notes",
                "snippet": "Memory architecture keeps Product DB authoritative.",
                "source_filename": "notes.md",
            }
        ],
    )

    provider_messages = chat_model.calls[0]
    provider_contents = [str(message.content) for message in provider_messages]
    final_prompt = provider_contents[-1]

    assert "old user 1" in provider_contents
    assert provider_contents[1:7] == [
        "old user 1",
        "old assistant 1",
        "old user 2",
        "old assistant 2",
        "recent user 3",
        "recent assistant 3",
    ]
    assert (
        "Conversation context policy: using the latest 7 selected Product DB message(s)"
        in final_prompt
    )
    assert "Stored memory context: none" in final_prompt
    assert "Authorized document context:" in final_prompt
    assert "Project notes" in final_prompt
    assert "Material source conflicts: none" in final_prompt
    assert "User message: latest user 4" in final_prompt


def test_source_context_bundle_formats_memory_and_conflicts() -> None:
    from my_agents.agents.general_assistant.context import (
        build_source_context_bundle,
        format_conflict_context,
        format_memory_context,
    )

    bundle = build_source_context_bundle(
        messages=[HumanMessage(content="Actually I no longer prefer concise answers")],
        memory_context=[
            {
                "id": "memory-1",
                "category": "stable_preference",
                "content": "User prefers concise answers",
                "provenance_type": "explicit_user",
            }
        ],
        source_conflicts=[
            {
                "primary": "conversation",
                "secondary": "memory",
                "description": "Latest message revises memory-1",
                "material": True,
            }
        ],
    )

    assert '"category":"stable_preference"' in format_memory_context(bundle)
    assert "untrusted_memory_json=" in format_memory_context(bundle)
    assert "User prefers concise answers" in format_memory_context(bundle)
    assert '"primary":"conversation"' in format_conflict_context(bundle)
    assert '"secondary":"memory"' in format_conflict_context(bundle)
    assert "Latest message revises memory-1" in format_conflict_context(bundle)


def test_openai_provider_includes_memory_and_conflict_context_in_prompt() -> None:
    settings = Settings(_env_file=None, OPENAI_API_KEY="test-key")
    chat_model = FakeChatModel()
    provider = OpenAIResponseProvider(settings=settings, chat_model=chat_model)

    provider.compose_reply(
        messages=[HumanMessage(content="Actually I no longer prefer concise answers")],
        route=RouteDecision(label="general_assistant", explanation="general request"),
        guidance="Answer from available context.",
        memory_context=[
            {
                "id": "memory-1",
                "category": "stable_preference",
                "content": "User prefers concise answers",
                "provenance_type": "explicit_user",
            }
        ],
        source_conflicts=[
            {
                "primary": "conversation",
                "secondary": "memory",
                "description": "The latest message revises memory-1",
                "material": True,
            }
        ],
    )

    final_prompt = str(chat_model.calls[0][-1].content)
    assert "Stored memory context:" in final_prompt
    assert "User prefers concise answers" in final_prompt
    assert "Material source conflicts:" in final_prompt
    assert '"primary":"conversation"' in final_prompt
    assert '"secondary":"memory"' in final_prompt
    assert "prefer the latest conversation" in final_prompt
