# Phase 1 --- Core Foundation: Detailed Implementation Specification

**Document:** `03_phase_1_foundation_spec.md`\
**Version:** 1.2\
**Status:** Code delivered; Windows verification in progress\
**Date:** 2026-12-29

------------------------------------------------------------------------

## 0. Implementation record (2026-12-29)

Where this section differs from the text below, this section applies.

### Delivery status

| Chunk | Passed on Linux (Python 3.12) | Confirmed on Windows |
|---|---|---|
| `uv` setup, `trader` package | n/a | Yes (hello message) |
| Tool config, `core` types, clock, tests | Yes | Yes (tests) |
| Config files, loader, tests | Yes | Not yet reported |
| Logging, CLI, README, `.env.example` | Yes (43 tests, Ruff) | Not yet reported |
| Fresh-clone check | n/a | Not yet reported |

### Decisions made while building

-   One `trader` project with subpackages. No `uv` workspace.
-   Python 3.12 pinned in `.python-version`. Work branch:
    `phase-1-foundation`. Terminal: cmd.
-   Runtime: `pydantic`, `pyyaml`, `tzdata`. Dev: `pytest`, `ruff`.
    No `pydantic-settings`, no type checker.
-   Ruff: line length 100; rules E, F, I, UP, B, DTZ.
-   Symbols: 1--5 letters, optional dot and one class letter (`BRK.B`).
    Hyphens and digits are rejected.
-   Prices are positive, finite floats. Volume is a non-negative integer.
    `Decimal` for the ledger is still open.
-   A `1d` bar starts and ends on the same New York date. A `1h` bar is at
    most one hour. Exchange-calendar checks are Phase 2.
-   `backtest.yaml` records `fill_convention: next_bar_open` only.
    Base currency is USD only.
-   Config paths must be relative. Duplicate and unknown keys are errors.
    No environment variable overrides.
-   Logs go to stderr in UTC. No log files yet.
-   CLI: `argparse`; `--config` defaults to `configs/base.yaml`; exit code
    1 on configuration errors.
-   Script entry point: `trader = "trader.cli.main:main"`.

### Deferred

-   `interfaces.py` (data, strategy and execution protocols): added when
    first used. The `Clock` protocol is in `clock.py`.
-   `DatasetMetadata`: Phase 2. `TargetPositionIntent` and
    `ExperimentMetadata`: Phase 3.

## 1. Purpose

Phase 1 creates the engineering skeleton and the small set of shared
contracts on which later data, research, simulation, portfolio, and
execution modules will depend.

It is not the phase for downloading market data, building alpha
strategies, writing a backtester, connecting a broker, or deploying to
the cloud.

**Phase 1 outcome:** a clean, installable, testable Python package on
Windows, with validated configuration, consistent logging, stable core
domain types, documented boundaries, and a working CLI smoke test.

## 2. Scope boundaries

### Included

-   Repository and package layout.
-   Python project metadata and dependency locking.
-   Configuration loading and validation.
-   Core domain models and enums.
-   UTC/timeframe/symbol conventions.
-   Minimal interfaces for anticipated extension points.
-   Structured logging and error conventions.
-   CLI entry point with `info` and `validate-config` (or equivalent)
    commands.
-   Unit tests, fixtures, and basic architecture boundary tests.
-   Developer setup and project conventions.

### Explicitly excluded

-   Market-data provider implementation or API credentials.
-   Historical data downloads.
-   Parquet datasets or DuckDB query layer.
-   Feature engineering.
-   Strategy implementations or alpha hypotheses.
-   Portfolio optimizer, sleeves, or allocation logic.
-   Order manager, fill simulator, and broker connectivity.
-   Backtesting engine.
-   Dashboard or web frontend.
-   Cloud deployment, containers, orchestration, or distributed
    services.

Do not create empty files for every future module. Create only
directories and code needed by this phase.

## 3. Target environment

  -----------------------------------------------------------------------
  Item                                Baseline
  ----------------------------------- -----------------------------------
  OS                                  Windows 10/11

  Hardware                            One computer, 32 GB RAM

  Python                              Python 3.12+; pin the selected
                                      minor version in project
                                      documentation/config

  Environment manager                 `uv`

  Language                            Python

  Package layout                      `src/` layout

  Tests                               Pytest

  Lint/format                         Ruff

  Configuration                       YAML validated with Pydantic

  Version control                     Git
  -----------------------------------------------------------------------

Avoid platform-specific path assumptions. Use `pathlib.Path`. Do not
hardcode `C:\\...` paths into package code.

## 4. Repository skeleton to create

``` text
trader/
├── pyproject.toml
├── uv.lock
├── README.md
├── .gitignore
├── .env.example
├── configs/
│   ├── base.yaml
│   ├── data.yaml
│   ├── portfolio.yaml
│   └── backtest.yaml
├── research/
│   ├── notebooks/
│   ├── experiments/
│   └── reports/
├── src/
│   └── trader/
│       ├── __init__.py
│       ├── __main__.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── enums.py
│       │   ├── exceptions.py
│       │   ├── models.py
│       │   ├── clock.py
│       │   └── config.py
│       ├── monitoring/
│       │   ├── __init__.py
│       │   └── logging.py
│       └── cli/
│           ├── __init__.py
│           └── main.py
└── tests/
    ├── unit/
    │   ├── test_models.py
    │   ├── test_architecture.py
    │   ├── test_config.py
    │   ├── test_clock.py
    │   └── test_logging.py
    ├── integration/
    │   └── test_cli.py
    └── fixtures/
```

Future module directories such as `data/`, `strategies/`, `portfolio/`,
`risk/`, `execution/`, and `backtesting/` should be added when their
phase starts.

## 5. Dependency policy

Keep Phase 1 dependencies small.

### Runtime dependencies

-   `pydantic` for validated settings and domain validation where
    appropriate.
-   `pydantic-settings` only if environment-variable settings are
    actually used.
-   `PyYAML` for YAML parsing.
-   `tzdata`, because Windows has no system IANA timezone database for
    `zoneinfo`.

### Development dependencies

-   `pytest`
-   `ruff`
-   Optional type checker only if selected and configured consistently.

Do not add Polars, NumPy, DuckDB, Plotly, MLflow, broker SDKs, or
market-data libraries in Phase 1. They belong to later phases and should
be added when used.

Use `pyproject.toml` as the source of project metadata and dependency
declarations. Commit `uv.lock`. Do not commit virtual environments.

## 6. Configuration design

### 6.1 Requirements

-   YAML files hold non-secret configuration.
-   Pydantic models validate configuration on load.
-   Environment-specific paths and secrets must not be embedded in
    committed YAML.
-   Defaults should be explicit and documented.
-   Invalid or unknown critical settings should fail at startup rather
    than be silently ignored.
-   Configuration should be loadable from a known path, with a
    documented default.
-   Tests should use temporary config files and never require real
    credentials.

### 6.2 Initial configuration files

Composition rule: `--config` points to `base.yaml`. The loader also reads
`data.yaml`, `portfolio.yaml` and `backtest.yaml` from the same folder. A
top-level key defined twice is an error. All models set `extra="forbid"`.

`configs/base.yaml` --- application identity, environment, timezone
convention, log level, and local path roots.

`configs/data.yaml` --- placeholder policy settings only (market,
supported timeframes, session policy); no provider implementation or
credentials yet.

`configs/portfolio.yaml` --- placeholder defaults for currency and
future portfolio conventions; no allocation algorithm yet.

`configs/backtest.yaml` --- placeholder simulation convention fields
only if required by the core config schema. Do not pretend the
backtester exists.

Example baseline values:

``` yaml
app:
  name: trader
  environment: development
  log_level: INFO
```

``` yaml
# data.yaml
market:
  region: US
  timezone: America/New_York
  storage_timezone: UTC
  supported_timeframes:
    - 1h
    - 1d
  session_policy: regular_hours
```

The schema should validate timezone strings and supported timeframe
values. Avoid scattering these literals throughout the codebase.

## 7. Core domain contracts

Only define types that are genuinely shared and needed to establish
stable conventions. Prefer immutable models for data-transfer objects.

### 7.1 Enums

Define explicit enums for: - `Timeframe`: at minimum `1h` and `1d`. -
`Environment`: development, test, paper, production (even if only
development is used now). - `SessionPolicy`: regular hours and, if
needed as a declared future option, extended hours. - `Side` or
`OrderSide` only if an order-domain type is genuinely introduced in this
phase. Do not prematurely implement order behavior.

Use serialized values that are stable and readable. Avoid relying on
enum ordinal positions.

### 7.2 Symbol convention

Define a normalized symbol representation: - Uppercase US ticker
string. - Trim whitespace. - Reject empty strings and malformed
values. - Do not assume every symbol is a simple alphabetic ticker;
decide how to handle dots, hyphens, and class-share notation. - Do not
silently rewrite provider symbols without a provider mapping layer.

The core symbol is an internal canonical identifier, not a guarantee
that every vendor uses the same ticker spelling.

### 7.3 Timestamp convention

-   All internal event and market-data timestamps are timezone-aware.
-   Canonical storage timestamps are UTC.
-   Reject naive datetimes at core boundaries unless a function
    explicitly accepts a source-local timestamp and requires a timezone
    argument.
-   Exchange-session calculations use `America/New_York`.
-   Use an injectable clock abstraction so tests and simulations do not
    depend on wall-clock time.

Add tests for UTC conversion, naive timestamp rejection, and
daylight-saving boundary behavior where relevant.

### 7.4 Minimal shared models

Implement only the models needed for the next phase, for example: -
`InstrumentId` or a validated `Symbol`. - `Timeframe`. - `Bar` (required). - `DatasetMetadata` or
`DataSourceMetadata` if the data phase will depend on it. -
`TargetPositionIntent` only if the interface boundary is being
established now; otherwise finalize it in Phase 3. -
`ExperimentMetadata` can wait until the research phase.

For a canonical OHLCV bar, validate: - `high >= low`. - `high >= open`
and `high >= close`. - `low <= open` and `low <= close`. - Non-negative
volume. - Valid symbol and timeframe. - End after start; an `1h` bar may
be shorter than 60 minutes but never longer. A `1d` bar covers one
session, not 24 hours. - Finite numeric values; reject NaN and infinity at the domain
boundary.

Be precise about whether timestamps represent interval start or end.
Recommended: store both `timestamp_start_utc` and `timestamp_end_utc` in
the canonical bar contract. The bar is only available to a strategy
after its `available_at_utc`.

Include `available_at_utc`, which must be at or after
`timestamp_end_utc`. A strategy may use the bar only from that time.
Calendar-based interval checks belong to Phase 2.

Do not add provider-specific columns to the core `Bar` type. Keep source
lineage in ingestion/dataset metadata.

## 8. Interfaces and dependency boundaries

Define small Python protocols or abstract interfaces only for extension
points required by upcoming phases.

Potential contracts: - `Clock`: returns current aware UTC time. -
`MarketDataProvider`: later fetches raw bars; keep provider-specific
request/response details out of core. - `BarRepository` or
`MarketDataStore`: later loads/stores canonical bars. - `Strategy`:
later consumes a defined data context and emits intents. -
`ExecutionGateway`: future boundary for paper/live order submission; do
not implement broker behavior now.

Do not create a generic plugin framework. Do not add abstract methods
for hypothetical functionality. Every interface needs a consumer or a
clear near-term Phase 2/3 use.

### Dependency direction

Allowed: - `core` is imported by other modules. - `monitoring` may be
used by application/CLI modules. - `cli` composes configuration and
services.

Disallowed: - `core` importing `data`, `strategies`, `portfolio`,
`risk`, `execution`, or `backtesting`. - Domain models importing
provider SDKs. - Strategy code importing broker clients. - Global
singleton service containers. - Circular imports.

Document these rules in the README or an architecture note and add a
simple test or lint/static check where practical.

## 9. Error handling

Create a small exception hierarchy with useful context, for example: -
`TraderError` as application base exception. - `ConfigurationError`. -
`ValidationError` only if it adds value beyond Pydantic's errors; do not
shadow confusingly. - `DataError` can be introduced with Phase 2 rather
than now.

Rules: - Raise exceptions with actionable messages. - Do not swallow
exceptions and continue with invalid state. - CLI should return a
non-zero exit code on invalid configuration or failed validation. -
Avoid broad `except Exception` except at a top-level CLI boundary where
the error is logged and the process exits cleanly.

## 10. Logging

Implement one logging setup function in `monitoring/logging.py`.

Requirements: - Use Python's standard `logging` package initially. -
Consistent timestamp, severity, logger name, and message. - Console
output suitable for Windows terminal. - Configurable level. - Avoid
duplicate handlers when setup is called more than once. - Do not log
secrets, tokens, account identifiers, or full environment dumps. - Keep
logs separate from research result artifacts. - Include exception stack
traces for unexpected top-level failures.

Structured JSON logging can be added later if operational needs justify
it; Phase 1 does not require an external logging service.

## 11. CLI

Provide a minimal entry point, for example:

``` bat
uv run trader --help
uv run trader info
uv run trader validate-config --config configs/base.yaml
```

The exact CLI library is a design choice. A small standard-library
`argparse` implementation is sufficient; do not add a dependency just
for two commands.

### `info`

Print: - Application name and version. - Python version. -
Environment. - Config path if loaded. - Supported timeframes. - Storage
and exchange timezone conventions.

It must not print secrets or sensitive environment values.

### `validate-config`

-   Load selected YAML config.
-   Validate against Pydantic schema.
-   Print concise success or actionable validation errors.
-   Return exit code 0 on success, non-zero on failure.

## 12. Tests and acceptance criteria

### 12.1 Unit tests

**Models** - Valid symbol accepted and normalized. - Empty/malformed
symbol rejected. - Valid timeframe accepted; unsupported timeframe
rejected. - Valid OHLCV bar accepted. - Invalid OHLC relationships
rejected. - Negative volume rejected. - Non-finite prices rejected. -
Naive timestamps rejected. - Bar start must precede bar end.

**Added in v1.1** - A 30-minute `1h` bar is accepted; a longer one is
rejected. `available_at_utc` before the bar end is rejected.
`America/New_York` loads in a fresh Windows environment. An unknown or
duplicated config key fails validation.

**Configuration** - Valid YAML loads. - Missing required settings fail
clearly. - Invalid timezone or timeframe fails validation. -
Unknown/unsupported values fail clearly. - Environment overrides, if
implemented, are tested and documented.

**Clock** - System clock returns aware UTC time. - Fake clock can be
injected and controlled. - No test depends on sleeping or real
wall-clock timing.

**Logging** - Setup is idempotent (no duplicate handlers). - Configured
level is respected. - Exceptions can be logged with traceback. - Secrets
are not included in test output.

### 12.2 Integration tests

-   CLI help runs.
-   `info` command exits successfully.
-   Valid config validation exits 0.
-   Invalid config validation exits non-zero.
-   Package runs from the installed `src/` layout, not only from the
    repository root by accidental path behavior.

### 12.3 Phase 1 acceptance checklist

-   [ ] Repository created with `src/` layout.
-   [ ] `pyproject.toml` complete and dependencies locked.
-   [ ] Fresh Windows environment can install project.
-   [ ] `uv.lock` committed.
-   [ ] `.gitignore` excludes `.venv`, local data, logs, secrets,
    caches, and generated reports as appropriate.
-   [ ] `.env.example` contains names/placeholders only, no credentials.
-   [ ] Core domain conventions documented.
-   [ ] Models validate the agreed invariants.
-   [ ] Config loads and fails fast on invalid values.
-   [ ] Logging is consistent and idempotent.
-   [ ] CLI `--help`, `info`, and `validate-config` work.
-   [ ] Unit and integration tests pass.
-   [ ] Ruff checks pass.
-   [ ] No circular dependencies or upward imports from `core`.
-   [ ] README includes setup, commands, project boundaries, and current
    limitations.

## 13. Suggested implementation order

1.  Create repository and initialize Git.
2.  Add `pyproject.toml`, `uv` environment, lockfile, and Ruff/Pytest
    configuration.
3.  Create package skeleton and verify import.
4.  Implement enums and foundational value objects.
5.  Implement timestamp and clock conventions.
6.  Agree the canonical `Bar` schema and implement it in this phase.
7.  Implement Pydantic config models and YAML loader.
8.  Add logging setup and exception conventions.
9.  Add CLI commands.
10. Add tests for each contract as it is implemented.
11. Update README and verify fresh-environment setup.

## 14. Definition of done

Phase 1 is complete when a developer can clone the repository on the
target Windows machine, install the locked environment, inspect the
application configuration, run the CLI, and execute all tests and lint
checks successfully.

The codebase must contain no market-data download code, no strategy
logic, no portfolio allocation behavior, and no broker integration at
this point. Those are later phases.

## 15. Handoff to Phase 2

Phase 2 may begin only after: - Core symbol, timeframe, and timestamp
conventions are agreed. - The canonical bar schema and interval labeling
are documented. - Config loading and tests are stable. - Data directory
paths are configurable and excluded from Git. - The provider adapter can
be added without importing provider code into `core`.

Phase 2 should begin with a small, inspectable sample dataset and one
provider, not a bulk download of the entire intended universe.
