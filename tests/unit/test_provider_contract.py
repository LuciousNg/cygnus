from time import monotonic
from uuid import uuid4

import pytest
from pydantic import BaseModel, ValidationError

from cygnus.providers.contracts import (
    Destination,
    LLMProvider,
    Message,
    ProviderErrorCode,
    ProviderFailure,
    ProviderName,
    ProviderRequest,
    ProviderResponse,
    TokenUsage,
)


class Answer(BaseModel):
    answer: str


class FakeProvider:
    def __init__(self, payload: object, usage: TokenUsage | None = None) -> None:
        self.payload = payload
        self.usage = usage

    def complete[Output: BaseModel](
        self, request: ProviderRequest[Output], /
    ) -> ProviderResponse[Output] | ProviderFailure:
        try:
            value = request.response_schema.model_validate(self.payload)
        except ValidationError:
            return ProviderFailure(code=ProviderErrorCode.INVALID_STRUCTURED_OUTPUT)
        return ProviderResponse[Output](
            value=value, destination=request.destination, latency_seconds=0, usage=self.usage
        )


@pytest.fixture
def request_data() -> ProviderRequest[Answer]:
    return ProviderRequest[Answer](
        run_id=uuid4(),
        destination=Destination(provider=ProviderName.ANTHROPIC, model="fake-fixture"),
        messages=(Message(role="user", content="Synthetic test question."),),
        response_schema=Answer,
        deadline_monotonic=monotonic() + 1,
        max_output_tokens=20,
    )


@pytest.mark.parametrize("usage", [None, TokenUsage(input_tokens=0)])
def test_fake_provider_contract_preserves_unknown_usage(
    request_data: ProviderRequest[Answer], usage: TokenUsage | None
) -> None:
    provider: LLMProvider = FakeProvider({"answer": "fixture"}, usage)
    result = provider.complete(request_data)

    assert isinstance(result, ProviderResponse)
    assert result.value == Answer(answer="fixture")
    assert result.destination == request_data.destination
    assert result.usage == usage
    assert "Synthetic test question." not in repr(request_data)


def test_fake_provider_rejects_invalid_output(request_data: ProviderRequest[Answer]) -> None:
    provider: LLMProvider = FakeProvider({"unexpected": "fixture"})
    result = provider.complete(request_data)

    assert isinstance(result, ProviderFailure)
    assert result.code is ProviderErrorCode.INVALID_STRUCTURED_OUTPUT
    assert not result.retryable
    assert "unexpected" not in str(result)


@pytest.mark.parametrize("code", list(ProviderErrorCode))
def test_only_transient_errors_are_retryable(code: ProviderErrorCode) -> None:
    assert ProviderFailure(code=code).retryable is (
        code
        in {
            ProviderErrorCode.TIMEOUT,
            ProviderErrorCode.RATE_LIMIT,
            ProviderErrorCode.TRANSIENT_UPSTREAM,
        }
    )
