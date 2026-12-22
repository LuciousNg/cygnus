"""Typed, credential-free configuration for the CLI."""

from pathlib import PurePosixPath
from typing import Annotated, Literal, Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

from cygnus.providers.contracts import Destination, ModelName, ProviderName


class ConfigModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, hide_input_in_errors=True)


class FallbackConfig(ConfigModel):
    enabled: Annotated[bool, Field(strict=True)] = False
    provider: ProviderName | None = None
    model: ModelName | None = None

    @model_validator(mode="after")
    def check_destination(self) -> Self:
        if (self.provider is None) != (self.model is None):
            raise ValueError("Provide both fallback provider and model.")
        if self.enabled and self.provider is None:
            raise ValueError("Enabled fallback requires a provider and model.")
        return self

    @property
    def destination(self) -> Destination | None:
        if not self.enabled or self.provider is None or self.model is None:
            return None
        return Destination(provider=self.provider, model=self.model)


class LLMConfig(Destination):
    timeout_seconds: Annotated[int, Field(strict=True, ge=1, le=300)] = 30
    call_budget: Annotated[int, Field(strict=True, ge=1, le=10)] = 3
    max_output_tokens: Annotated[int, Field(strict=True, ge=1, le=32_768)] = 1024
    fallback: FallbackConfig = Field(default_factory=FallbackConfig)

    @model_validator(mode="after")
    def check_fallback_destination(self) -> Self:
        fallback = self.fallback.destination
        if (
            self.fallback.enabled
            and fallback is not None
            and (fallback.provider, fallback.model) == (self.provider, self.model)
        ):
            raise ValueError("Enabled fallback must differ from the primary destination.")
        return self

    @property
    def destination(self) -> Destination:
        return Destination(provider=self.provider, model=self.model)


class GitHubConfig(ConfigModel):
    default_repository: (
        Annotated[str, StringConstraints(strict=True, pattern=r"^[A-Za-z0-9-]+/[A-Za-z0-9_.-]+$")]
        | None
    ) = None


class AgentConfig(ConfigModel):
    max_retries: Annotated[int, Field(strict=True, ge=0)] = 2
    confidence_threshold: Annotated[float, Field(strict=True, ge=0, le=1)] = 0.75


class SandboxConfig(ConfigModel):
    runtime: Literal["docker"] = "docker"
    network_enabled: Annotated[bool, Field(strict=True)] = False
    timeout_seconds: Annotated[int, Field(strict=True, gt=0)] = 600
    memory_limit: Annotated[str, StringConstraints(pattern=r"^[1-9][0-9]*[kmg]$")] = "2g"
    cpus: Annotated[int, Field(strict=True, gt=0)] = 2

    @field_validator("network_enabled")
    @classmethod
    def require_offline(cls, enabled: bool) -> bool:
        if enabled:
            raise ValueError("The initial sandbox profile requires offline validation.")
        return enabled


class ValidationConfig(ConfigModel):
    commands: tuple[tuple[Annotated[str, StringConstraints(strict=True)], ...], ...] = ()

    @field_validator("commands")
    @classmethod
    def check_command_vectors(
        cls, commands: tuple[tuple[str, ...], ...]
    ) -> tuple[tuple[str, ...], ...]:
        for argv in commands:
            if not argv or not PurePosixPath(argv[0]).is_absolute() or "\x00" in "".join(argv):
                raise ValueError("Use argv lists with an absolute Linux executable path.")
        return commands


class StorageConfig(ConfigModel):
    database_path: Annotated[str, StringConstraints(strict=True, min_length=1)] = (
        ".cygnus/runs.sqlite3"
    )


class CygnusConfig(ConfigModel):
    llm: LLMConfig
    github: GitHubConfig = Field(default_factory=GitHubConfig)
    agent: AgentConfig = Field(default_factory=AgentConfig)
    sandbox: SandboxConfig = Field(default_factory=SandboxConfig)
    validation: ValidationConfig = Field(default_factory=ValidationConfig)
    storage: StorageConfig = Field(default_factory=StorageConfig)
