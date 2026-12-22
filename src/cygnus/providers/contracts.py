"""Provider-neutral types used by the application and provider adapters."""

from enum import StrEnum
from typing import Annotated, Literal, Protocol

from pydantic import UUID4, BaseModel, ConfigDict, Field, StringConstraints


class ProviderName(StrEnum):
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    GEMINI = "gemini"


type ModelName = Annotated[
    str,
    StringConstraints(
        strict=True, min_length=1, max_length=200, pattern=r"^[A-Za-z0-9][A-Za-z0-9_.:/-]*$"
    ),
]


class Destination(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    provider: ProviderName
    model: ModelName


class Message(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    role: Literal["system", "user", "assistant"]
    content: Annotated[str, Field(strict=True, min_length=1, max_length=65_536, repr=False)]


class ProviderRequest[Output: BaseModel](BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    run_id: UUID4
    destination: Destination
    messages: Annotated[tuple[Message, ...], Field(min_length=1, max_length=32, repr=False)]
    response_schema: type[Output]
    deadline_monotonic: Annotated[float, Field(gt=0, allow_inf_nan=False)]
    max_output_tokens: Annotated[int, Field(strict=True, ge=1, le=32_768)]


class TokenUsage(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    input_tokens: Annotated[int, Field(strict=True, ge=0)] | None = None
    output_tokens: Annotated[int, Field(strict=True, ge=0)] | None = None


class ProviderResponse[Output: BaseModel](BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    value: Output = Field(repr=False)
    destination: Destination
    latency_seconds: Annotated[float, Field(ge=0, allow_inf_nan=False)]
    usage: TokenUsage | None = None


class ProviderErrorCode(StrEnum):
    AUTHENTICATION = "authentication"
    UNSUPPORTED_CAPABILITY = "unsupported_capability"
    TIMEOUT = "timeout"
    RATE_LIMIT = "rate_limit"
    TRANSIENT_UPSTREAM = "transient_upstream_failure"
    INVALID_STRUCTURED_OUTPUT = "invalid_structured_output"
    POLICY_DENIAL = "policy_denial"


class ProviderFailure(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)

    code: ProviderErrorCode
    retry_after_seconds: Annotated[float, Field(ge=0, allow_inf_nan=False)] | None = None

    @property
    def retryable(self) -> bool:
        return self.code in {
            ProviderErrorCode.TIMEOUT,
            ProviderErrorCode.RATE_LIMIT,
            ProviderErrorCode.TRANSIENT_UPSTREAM,
        }


class LLMProvider(Protocol):
    """Accept screened input and return screened, schema-validated output or a safe failure."""

    def complete[Output: BaseModel](
        self, request: ProviderRequest[Output], /
    ) -> ProviderResponse[Output] | ProviderFailure: ...
