# M0 Quality CI findings

## Verified run

The latest visible `main` run at review was **Quality #6**, run ID `50986697500`, job `157407297062`, with conclusion **failure**. Its commit was `706a25a3dfb53dc39f8cc5bf1ccda1d043bbf08c`, which matched local `HEAD` and `origin/main` before the documentation edits. The anonymous API returned HTTP 404. The existing signed-in GitHub session allowed read-only inspection of the run and job. [Quality run #6](https://github.com/LuciousNg/cygnus/actions/runs/50986697500) · [Quality job](https://github.com/LuciousNg/cygnus/actions/runs/50986697500/job/157407297062)

## Workflow and first failure

The step names and commands below were checked against `.github/workflows/quality.yml` at the exact run commit using `git show`. The tracked tree at that commit has only `.gitkeep` files under `tests/`. Its `pyproject.toml` points Pytest at `tests`. [Run workflow file](https://github.com/LuciousNg/cygnus/actions/runs/50986697500/workflow)

| Quality step | Command | Observed result |
|---|---|---|
| Install dependencies | `uv sync --extra dev` | Passed. The log reports installation of 100 packages. |
| Ruff | `uv run ruff check .` | Passed. `All checks passed!` |
| Mypy | `uv run mypy src` | Passed. `Success: no issues found in 3 source files`. |
| Pytest | `uv run pytest` | **First failing step.** `collected 0 items`, `no tests ran`, and `Process completed with exit code 5.` |

Pytest exit code 5 means no tests were collected. The empty test scaffold explains the verified failure. The run also displayed non-fatal Node runtime and uv cache-key warnings. [Pytest exit codes](https://docs.pytest.org/en/stable/reference/exit-codes.html) · [Failing log line](https://github.com/LuciousNg/cygnus/actions/runs/50986697500/job/157407297062#step:8:22)

## One proposed correction

In a separately authorized workflow change, make the Pytest gate explicitly phase-aware. During M0, skip starting Pytest under an explicit M0 condition and display `No tests yet in M0` as a separate job step or summary. Keep dependency installation, Ruff and mypy required. In the M1 change that introduces the first meaningful foundation tests, remove the M0-only condition and require the normal `uv run pytest` step. Zero collection and any other nonzero test outcome then fail the gate. This preserves honest test status without altering exit codes or adding placeholder tests.

No workflow changes or run reruns were performed during M0 review. The findings describe the observed run only.
