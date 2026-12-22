from pathlib import Path

import pytest

from cygnus.config.loader import MAX_CONFIG_BYTES, ConfigError, ConfigErrorCode, load_config
from cygnus.providers.contracts import Destination, ProviderName

SAMPLE = Path(__file__).resolve().parents[2] / ".cygnus.example.yml"


def test_example_config_loads_without_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "GITHUB_TOKEN"):
        monkeypatch.delenv(name, raising=False)

    config = load_config(SAMPLE)

    assert config.llm.destination == Destination(
        provider=ProviderName.ANTHROPIC, model="your-anthropic-model"
    )
    assert config.llm.timeout_seconds == 30
    assert config.llm.call_budget == 3
    assert config.llm.max_output_tokens == 1024
    assert config.llm.fallback.destination is None
    assert config.github.default_repository is None
    assert config.validation.commands == (("/usr/local/bin/python", "-m", "pytest"),)


@pytest.mark.parametrize("enabled", [True, False])
def test_fallback_destination_requires_opt_in(tmp_path: Path, enabled: bool) -> None:
    path = tmp_path / "config.yml"
    path.write_text(
        "llm:\n  provider: anthropic\n  model: first\n  fallback:\n"
        f"    enabled: {str(enabled).lower()}\n    provider: openai\n    model: second\n",
        encoding="utf-8",
    )

    destination = load_config(path).llm.fallback.destination

    assert destination == (
        Destination(provider=ProviderName.OPENAI, model="second") if enabled else None
    )


@pytest.mark.parametrize(
    "body",
    [
        "llm: {provider: unsupported, model: example}",
        "llm: {provider: anthropic, model: ''}",
        "llm: {provider: anthropic, model: example, timeout_seconds: 0}",
        "llm: {provider: anthropic, model: example, call_budget: '3'}",
        "llm: {provider: anthropic, model: example, max_output_tokens: 32769}",
        "llm: {provider: anthropic, model: example, fallback: {enabled: true}}",
        "llm: {provider: anthropic, model: example, fallback: {provider: openai}}",
        "llm: {provider: anthropic, model: example, "
        "fallback: {enabled: true, provider: anthropic, model: example}}",
        "llm: {provider: anthropic, model: example}\nsandbox: {network_enabled: true}",
        "llm: {provider: anthropic, model: example}\nsandbox: {network_enabled: 0}",
        "llm: {provider: anthropic, model: example}\nvalidation: {commands: [pytest]}",
        "llm: {provider: anthropic, model: example}\nvalidation: {commands: [[pytest]]}",
    ],
)
def test_rejects_invalid_typed_fields(tmp_path: Path, body: str) -> None:
    path = tmp_path / "invalid.yml"
    path.write_text(body, encoding="utf-8")

    with pytest.raises(ConfigError) as caught:
        load_config(path)

    assert caught.value.code is ConfigErrorCode.INVALID_FIELDS


@pytest.mark.parametrize(
    ("contents", "code"),
    [
        (None, ConfigErrorCode.NOT_FOUND),
        (b"llm: [", ConfigErrorCode.INVALID_YAML),
        (b"llm:\n  model: original\n  model: duplicate\n", ConfigErrorCode.INVALID_YAML),
        (b"llm: &recursive [*recursive]", ConfigErrorCode.INVALID_YAML),
        (b"llm: !!map [invalid]", ConfigErrorCode.INVALID_YAML),
        (b"\xff", ConfigErrorCode.INVALID_YAML),
        (b" " * (MAX_CONFIG_BYTES + 1), ConfigErrorCode.TOO_LARGE),
    ],
)
def test_reports_file_and_yaml_errors(
    tmp_path: Path, contents: bytes | None, code: ConfigErrorCode
) -> None:
    path = tmp_path / "config.yml"
    if contents is not None:
        path.write_bytes(contents)

    with pytest.raises(ConfigError) as caught:
        load_config(path)

    assert caught.value.code is code
