from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from promptmachine_eval.runner import PromptTester


@pytest.mark.parametrize("stop_reason", ["end_turn", "refusal"])
async def test_haiku_request_through_prompt_tester(stop_reason: str) -> None:
    create = AsyncMock(
        return_value=SimpleNamespace(
            stop_reason=stop_reason,
            content=[
                SimpleNamespace(type="thinking"),
                SimpleNamespace(type="text", text="ok"),
            ],
            usage=SimpleNamespace(input_tokens=10, output_tokens=3),
        )
    )
    tester = PromptTester(anthropic_api_key="test-key")
    tester._clients["anthropic"] = SimpleNamespace(messages=SimpleNamespace(create=create))

    result = await tester.test_one("hi", "claude-haiku-5-5", temperature=0.6)

    assert create.call_args.kwargs["model"] == "claude-haiku-5-5"
    assert create.call_args.kwargs["extra_body"] == {"output_config": {"effort": "low"}}
    assert "temperature" not in create.call_args.kwargs
    if stop_reason == "refusal":
        assert result.error == "Anthropic refused the request"
        assert result.response == ""
    else:
        assert result.error is None
        assert result.response == "ok"
