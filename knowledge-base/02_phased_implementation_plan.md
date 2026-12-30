# Trader Platform --- Phased Implementation Plan

**Document:** `02_phased_implementation_plan.md`\
**Version:** 1.2\
**Status:** Proposed baseline for prototype v1\
**Date:** 2026-12-29

------------------------------------------------------------------------

## 1. Delivery strategy

Build a local, research-first modular monolith for US equities and ETFs
using daily and 1-hour bars. The implementation should progress
vertically: each phase produces a runnable, testable capability. Do not
build speculative infrastructure or create empty modules for future
features.

The first objective is not live trading. It is a reliable research loop
with traceable data, repeatable experiments, and credible simulation
assumptions.

## 2. Phase overview

  -----------------------------------------------------------------------
  Phase             Name              Main outcome      Exit condition
  ----------------- ----------------- ----------------- -----------------
  0                 Scope and         Decisions,        Clean local
                    engineering setup repository,       project and
                                      environment and   baseline tests
                                      conventions       

  1                 Core foundation   Domain contracts, Package runs and
                                      config, logging,  core contracts
                                      CLI, tests        are validated

  2                 Market data       Ingestion,        A reproducible
                    pipeline          validation,       validated dataset
                                      canonical bars,   can be loaded
                                      Parquet/DuckDB    

  3                 Research and      Causal feature    One research
                    features          pipeline and      strategy can
                                      strategy          generate
                                      interface         reproducible
                                                        intents

  4                 Backtesting and   Event-driven      Deterministic
                    accounting        simulation,       end-to-end
                                      fills, costs,     historical
                                      ledgers           simulation

  5                 Portfolio and     Sleeves,          Standalone and
                    risk              aggregation,      combined
                                      netting,          portfolio results
                                      constraints,      reconcile
                                      attribution       

  6                 Robustness and    Walk-forward,     Strategy passes
                    paper readiness   diagnostics,      documented
                                      paper workflow    promotion gates

  7                 Hosting and       Cloud deployment  Portable
                    expansion         and additional    deployment and
                                      strategy/data     operational
                                      adapters          controls
  -----------------------------------------------------------------------

Phases can overlap modestly, but do not skip exit criteria.

## 3. Phase 0 --- Scope and engineering setup

### Work

-   Confirm Windows development environment and Python version.
-   Install `uv`, Git, and a code editor/IDE.
-   Create the repository and `src/` package layout.
-   Add `pyproject.toml`, lockfile, `.gitignore`, README, and
    `.env.example`.
-   Decide path conventions and local data directory location.
-   Record initial universe and session policy decisions, or mark them
    explicitly as unresolved.
-   Add basic CI locally through commands; hosted CI can be added later.

### Deliverables

-   Git repository with a minimal importable package.
-   Reproducible dependency installation.
-   Ruff and Pytest configured.
-   No credentials or market data committed to Git.

### Exit criteria

-   Fresh environment can install from the lockfile.
-   `python -m pytest` and Ruff run successfully.
-   Package imports from the `src/` layout.

## 4. Phase 1 --- Core foundation

**Status (2026-12-29):** code delivered. `core` tests are confirmed on
Windows; config, logging, CLI and the fresh-clone check are not yet
reported. Details are in `03_phase_1_foundation_spec.md`, section 0.
Next decision: the Phase 2 data vendor.

**Detailed implementation specification is in
`03_phase_1_foundation_spec.md`.**

### Work

-   Define core domain types and enums.
-   Define strategy, data-provider, storage, clock, and execution-facing
    interfaces only where needed by the first vertical slice.
-   Implement validated application configuration.
-   Implement structured logging and error conventions.
-   Add CLI entry point and health/info command.
-   Establish timestamp, symbol, timeframe, and identifier conventions.
-   Add unit tests and architecture boundary tests.
-   Document module dependency rules.

### Deliverables

-   Importable `trader` package.
-   Core models and interfaces with tests.
-   Validated YAML configuration.
-   Consistent logging.
-   CLI smoke test.
-   Developer setup instructions.

### Exit criteria

-   Invalid configuration fails fast with actionable messages.
-   Domain models reject invalid values.
-   UTC/timeframe/symbol conventions are documented and tested.
-   No business logic imports from higher-level modules into `core`.
-   Clean install and test run on the target Windows machine.

## 5. Phase 2 --- Market data pipeline

### Scope

Build a provider-agnostic historical bar pipeline. Start with one
source, then add a second only if it helps validate provider
independence or fill a genuine gap.

### Work packages

1.  Provider adapter contract and provider-specific implementation.
2.  Download/backfill orchestration with retries, rate-limit handling,
    and resumability.
3.  Raw response persistence and ingestion manifests.
4.  Schema validation: required fields, types, duplicates, nulls,
    invalid OHLC relationships, volume checks.
5.  Timestamp normalization to UTC and US exchange calendar/session
    classification.
6.  Canonical bar normalization with explicit interval semantics.
7.  Separate raw and processed Parquet datasets.
8.  DuckDB query/load interface.
9.  Data quality report and gap detection.
10. Corporate-action and price-adjustment metadata strategy.

11. Session-anchored hourly bars, including short final bars, checked
    against the exchange calendar.
12. `available_at_utc` with a configured publication lag per source.
13. Unadjusted bars plus a corporate-actions table; adjustment as of a
    given date.

### Important controls

-   Never silently fill missing bars.
-   Never overwrite raw source data.
-   Preserve provider and retrieval metadata.
-   Distinguish split-adjusted, dividend-adjusted, and unadjusted data.
-   Record data coverage and known limitations.
-   Validate early closes, holidays, daylight-saving transitions, and
    symbol changes.

### Deliverables

-   Download/backfill command.
-   Canonical daily and hourly bar schema.
-   Immutable raw store and normalized Parquet store.
-   Dataset manifest with source, time range, retrieval time, schema
    version, and adjustment basis.
-   Validation report.
-   Loader that returns a requested symbol/time range/timeframe.

### Exit criteria

-   A small controlled universe can be ingested repeatably.
-   Re-running ingestion does not create silent duplicate bars.
-   Bad records are rejected or quarantined with reasons.
-   Data can be queried from DuckDB without loading the entire universe.
-   Session and timestamp tests pass.

## 6. Phase 3 --- Research and feature pipeline

### Scope

Create a reproducible research loop and one baseline strategy
implementation. Do not start with complex ML or a large strategy zoo.

### Work

-   Define feature metadata and point-in-time availability.
-   Implement causal transformations (returns, rolling volatility,
    moving averages, volume features as appropriate).
-   Add warm-up handling and missing-value policies.
-   Build feature pipeline with explicit input/output schemas.
-   Define strategy lifecycle and standardized target-intent output.
-   Add strategy registry and parameter configuration.
-   Start the trial registry with the first backtest and set the holdout
    dates before looking at results.
-   Create experiment manifest capturing code revision, data snapshot,
    parameters, dates, and universe.
-   Add a baseline strategy as an engineering fixture, not as a presumed
    alpha.
-   Ensure all features at time t use only information available at t.

### Deliverables

-   Tested feature pipeline.
-   Strategy interface and registry.
-   One simple example strategy.
-   Reproducible experiment manifest.
-   Research report template.

### Exit criteria

-   Same inputs and config produce the same outputs.
-   Feature calculations pass hand-checked fixtures.
-   Future-data perturbation tests show earlier features/signals do not
    change.
-   Strategy emits valid intents without direct order submission.

## 7. Phase 4 --- Backtesting and accounting

### Scope

Build the authoritative event-driven simulation path. Vectorized
screening may be added for speed but must not define a conflicting
accounting model.

### Work

-   Define event ordering and simulation clock.
-   Implement historical event/bar delivery.
-   Implement portfolio state: cash, positions, average cost,
    realized/unrealized P&L.
-   Implement order lifecycle and order state transitions.
-   Implement fill model with explicit timing and price assumptions.
-   Model commissions and configurable spread/slippage.
-   Define treatment of dividends, splits, and delistings within
    supported data scope.
-   Add trade and equity-curve ledger.
-   Add deterministic tests for orders, fills, cash, positions, and P&L.

### Critical assumptions

-   A signal calculated from a completed bar cannot fill at that same
    completed bar's close by default.
-   Decisions use only bars whose `available_at_utc` has passed; the
    order fills at the first eligible price after the decision.
-   Use a next eligible bar/open or another explicitly justified
    execution assumption.
-   Daily and hourly bar simulation cannot claim queue position or
    intrabar path knowledge it does not have.
-   If stop/limit logic depends on intrabar high/low, define
    conservative handling when both stop and target could be touched in
    one bar.
-   Partial fills and market impact should be modeled only to the extent
    supported by available data; disclose simplifications.

### Deliverables

-   Event-driven backtest engine.
-   Deterministic fill simulator.
-   Cash/position ledger.
-   Cost model.
-   Backtest result object and basic report.

### Exit criteria

-   Hand-calculated toy scenarios reconcile exactly.
-   No same-bar look-ahead fills under default policy.
-   Fees and slippage affect both cash and P&L correctly.
-   Repeated runs are deterministic.

## 8. Phase 5 --- Portfolio construction and risk

### Scope

Add multi-strategy coordination only after at least one strategy passes
standalone evaluation net of costs. Netted trades between sleeves use the
cross-price rule in the architecture document.

### Work

-   Implement virtual strategy sleeves and sleeve-level accounting.
-   Convert sleeve targets to a common exposure basis.
-   Implement deterministic aggregation and conflict policy.
-   Add master portfolio constraints: gross/net exposure, per-symbol
    concentration, cash/buying power, and optional sector caps when
    sector data is available.
-   Add order netting and fill/fee/slippage attribution.
-   Reconcile aggregate positions against sleeve allocations.
-   Add standalone versus combined reporting.
-   Add portfolio-level risk and correlation diagnostics.

### Deliverables

-   Sleeve ledger.
-   Portfolio constructor.
-   Risk constraint engine.
-   Order netting and allocation rules.
-   Strategy and portfolio attribution reports.

### Exit criteria

-   Sum of sleeve holdings and allocated cash reconciles to master
    portfolio within defined tolerances.
-   Net orders reconcile to aggregate target changes.
-   Costs are allocated consistently.
-   Constraint violations are blocked and logged.
-   Standalone and combined results can be compared on the same dataset
    and assumptions.

## 9. Phase 6 --- Robustness and paper-trading readiness

### Work

-   Walk-forward evaluation and out-of-sample reporting.
-   Parameter sensitivity and stability checks.
-   Regime and subperiod analysis.
-   Benchmark-relative performance.
-   Trade count and effective sample-size assessment.
-   Multiple-testing awareness and experiment registry discipline.
-   Paper broker/data adapter selection and operational testing.
-   Restart/recovery, reconciliation, stale data, and kill-switch tests.
-   Monitoring for data gaps, delayed bars, order rejects, and position
    mismatches.

### Promotion gate

A strategy is not promoted based on one Sharpe number. Require: - Valid
data provenance. - No identified leakage. - Sufficient
trades/observations for the hypothesis. - Net performance after
plausible costs. - Out-of-sample and walk-forward stability. - Parameter
robustness. - Understandable drawdown and exposure profile. -
Operationally testable signal and order behavior.

Also require a logged trial count, a multiple-testing adjustment, a
confidence interval on Sharpe, and a single pass on the holdout.

### Deliverables

-   Robustness report.
-   Paper-trading runbook.
-   Operational monitoring and alerts.
-   Strategy promotion checklist.

## 10. Phase 7 --- Hosting and expansion

Defer until local research and paper workflow are stable.

Potential work: - Choose cloud host based on availability, cost, region,
persistence, and operational requirements. - Separate secrets from
configuration. - Add scheduler and process supervision. - Add backups
and data retention. - Add health checks and alerting. - Add broker
connectivity behind adapter interfaces. - Add additional strategies and
data sources. - Consider database/server infrastructure only when
concurrency, data volume, or uptime needs justify it.

The hosted system should run the same strategy and portfolio code as
local research, with environment-specific configuration rather than
separate logic.

## 11. Cross-phase engineering standards

### Testing

-   Unit tests for deterministic logic.
-   Integration tests for module boundaries.
-   Regression fixtures for known market-data edge cases.
-   Property/invariant tests for accounting and portfolio
    reconciliation.
-   No live external API dependency in ordinary unit tests.

### Code quality

-   Type hints for public interfaces.
-   Explicit schemas and validation.
-   Small modules with one responsibility.
-   No hidden global mutable state.
-   No strategy-specific branching in portfolio or execution internals.
-   Configuration is validated at application startup.

### Reproducibility

Each experiment records: - Experiment ID and timestamp. - Git commit or
source revision. - Strategy ID and version. - Parameter/config
snapshot. - Dataset ID, source, and adjustment basis. - Universe
definition. - Date range and timeframe. - Benchmark. - Cost and fill
model. - Random seed where applicable. - Result artifact locations.

### Data safety

-   Local market data and secrets are excluded from Git.
-   Raw data is immutable.
-   Data updates create manifests and versioned processed outputs.
-   Fail loudly on schema drift or unexpected data gaps.

## 12. Recommended first vertical slice

After Phase 1, the first end-to-end slice should be deliberately
small: 1. Ingest daily bars for a handful of liquid symbols from one
validated source. 2. Normalize and save to Parquet with a manifest. 3.
Load a date range using DuckDB. 4. Calculate a simple causal feature. 5.
Run a basic strategy to produce target intents. 6. Save a reproducible
experiment record.

The first slice uses daily bars only.

Do not build a sophisticated portfolio optimizer before this slice is
trustworthy.

## 13. Risks and mitigations

  -----------------------------------------------------------------------
  Risk                                Mitigation
  ----------------------------------- -----------------------------------
  Free data is incomplete or unstable Provider validation, manifests,
                                      quality reports, fallback source
                                      evaluation

  Survivorship bias                   Point-in-time universe work;
                                      clearly label fixed-universe tests

  Look-ahead leakage                  Explicit availability timestamps
                                      and future-perturbation tests

  Unrealistic fills                   Conservative next-bar assumptions
                                      and explicit cost model

  Overengineering                     Vertical slices; defer services and
                                      advanced optimizers

  RAM pressure                        Lazy scans, column projection,
                                      bounded batches, profiling

  Strategy correlation                Sleeve attribution and
                                      portfolio-level correlation/risk
                                      reports

  Reproducibility loss                Immutable datasets and experiment
                                      manifests
  -----------------------------------------------------------------------

## 14. Project operating rule

At every phase, prefer a small capability that can be run, inspected,
and tested over a broad but hollow framework. A phase is complete only
when its exit criteria pass and its limitations are documented.
