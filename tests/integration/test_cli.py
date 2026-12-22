import json
import os
import shutil
import subprocess
from pathlib import Path
from uuid import UUID

import pytest

SAMPLE = Path(__file__).resolve().parents[2] / ".cygnus.example.yml"


def run_cli(*args: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    executable = shutil.which("cygnus")
    assert executable is not None, "Install the Cygnus package before running these tests."
    return subprocess.run(
        [executable, *args], cwd=cwd, check=False, capture_output=True, text=True, timeout=15
    )


def test_installed_help_is_available_without_local_config(tmp_path: Path) -> None:
    result = run_cli("--help", cwd=tmp_path)

    assert result.returncode == 0
    assert "Cygnus CI/CD repair agent" in result.stdout
    assert "config" in result.stdout


def test_installed_command_accepts_valid_config_and_logs_run(tmp_path: Path) -> None:
    result = run_cli("config", "validate", "--config", str(SAMPLE), cwd=tmp_path)

    assert result.returncode == 0
    assert "Configuration is valid." in result.stdout
    start, finish = [json.loads(line) for line in result.stderr.splitlines()]
    assert start["event"] == "config_check_started"
    assert finish["event"] == "config_check_finished"
    assert finish["outcome"] == "passed"
    assert start["run_id"] == finish["run_id"]
    assert UUID(finish["run_id"]).version == 4
    assert start["stage"] == finish["stage"] == "config_validation"
    assert finish["elapsed_ms"] >= 0
    assert finish["timestamp"]


@pytest.mark.parametrize(
    ("contents", "code"),
    [
        (
            "llm: {provider: invalid, model: test}\nfixture_API_KEY: fixture_value",
            "config_invalid_fields",
        ),
        (
            "llm: {provider: anthropic, model: test, fixture_API_KEY: fixture_value}",
            "config_invalid_fields",
        ),
        ("llm: [fixture_API_KEY, fixture_value\n", "config_invalid_yaml"),
    ],
)
def test_errors_do_not_echo_config_paths_values_or_environment(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, contents: str, code: str
) -> None:
    secret_path = tmp_path / "fixture_file_marker.yml"
    secret_path.write_text(contents, encoding="utf-8")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fixture_environment_marker")

    result = run_cli("config", "validate", "-c", os.fspath(secret_path), cwd=tmp_path)

    assert result.returncode == 2
    first, second, message = result.stderr.splitlines()
    assert json.loads(first)["run_id"] == json.loads(second)["run_id"]
    assert json.loads(second)["outcome"] == "failed"
    assert json.loads(second)["error_code"] == code
    assert message.startswith(code)
    assert "YAML" in message
    combined = result.stdout + result.stderr
    for marker in (
        "fixture_API_KEY",
        "fixture_value",
        "fixture_file_marker",
        "fixture_environment_marker",
    ):
        assert marker not in combined


def test_default_path_reports_missing_config(tmp_path: Path) -> None:
    result = run_cli("config", "validate", cwd=tmp_path)

    assert result.returncode == 2
    assert "config_not_found" in result.stderr
    assert "--config" in result.stderr
