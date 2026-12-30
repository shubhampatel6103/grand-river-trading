# Trader Platform --- Architecture & Project Goals

**Document:** `01_architecture_and_goals.md`\
**Version:** 1.2\
**Status:** Proposed baseline for prototype v1\
**Date:** 2026-12-29

------------------------------------------------------------------------

## 1. Executive summary

Build a research-first, medium-frequency systematic trading platform for
US equities and ETFs. The first implementation runs locally on one
Windows development computer with 32 GB RAM. Python is the primary
language. The initial system must be useful without paid infrastructure,
colocation, nanosecond data, or distributed compute.

The architectural direction is a **modular monolith that is
multi-strategy-capable, but initially operated with one strategy at a
time**. Modules have explicit contracts and dependencies, but are
deployed and run as one application. This avoids premature microservices
while preserving clean seams for later expansion.

The platform must support: - Daily and 1-hour OHLCV research
initially. - Reproducible data ingestion and dataset versioning. -
Independent strategy research and standalone evaluation. - Shared
portfolio simulation with independent virtual strategy sleeves. -
Realistic, configurable execution and transaction-cost assumptions. -
Walk-forward and out-of-sample evaluation. - Paper-trading readiness
before any live capital is considered. - Later migration to online
hosting without redesigning the core domain model.

This is a research and engineering platform, not a promise of profitable
strategies. The first objective is to make research repeatable and make
invalid conclusions difficult to produce.

## 2. Project goals

### 2.1 Primary goals

1.  **Research integrity:** prevent look-ahead bias, survivorship bias,
    data leakage, accidental use of future information, and silent
    dataset changes.
2.  **Reproducibility:** every experiment identifies its strategy
    version, configuration, data snapshot, cost assumptions, code
    revision, and evaluation period.
3.  **Strategy isolation:** each strategy can be developed, backtested,
    and assessed without depending on portfolio or execution
    implementation details.
4.  **Portfolio coordination:** combine strategy target positions
    through explicit, testable allocation and risk rules.
5.  **Execution realism:** model order timing, fills, partial fills
    where supported, commissions, spread, slippage, buying power, and
    corporate actions at an appropriate level for hourly/daily trading.
6.  **Resource discipline:** run comfortably on a single 32 GB Windows
    machine; avoid distributed infrastructure until measured bottlenecks
    justify it.
7.  **Extensibility:** add data providers, strategies, brokers, and
    hosting environments through adapters and stable interfaces.

### 2.2 Non-goals for prototype v1

-   High-frequency or latency-sensitive trading.
-   Colocation, nanosecond timestamps, or direct market access
    optimization.
-   Full depth-of-book reconstruction.
-   Distributed compute, Kubernetes, Kafka, Spark, or microservices.
-   Autonomous strategy discovery or unrestricted machine-learning model
    search.
-   Immediate live-money execution.
-   A large universe of thousands of securities before data quality and
    universe construction are solved.
-   Treating free data as production-grade or assuming free
    commercial-use rights.

## 3. Confirmed operating constraints

  -----------------------------------------------------------------------
  Dimension                           Baseline
  ----------------------------------- -----------------------------------
  Market                              US equities

  Instruments                         Stocks and ETFs

  Research frequencies                Daily and 1-hour bars

  Development OS                      Windows

  Available hardware                  One computer, 32 GB RAM

  Primary language                    Python

  Initial infrastructure budget       Target \$0

  Trading horizon                     Medium-term; long-term may be
                                      evaluated later

  Hosting                             Cloud/online deployment deferred;
                                      design for portability

  Data limitations                    No colocation, nanosecond feed, or
                                      expensive institutional data
  -----------------------------------------------------------------------

### 3.1 Working assumptions requiring validation

-   Initial hourly research will use regular trading hours (09:30--16:00
    America/New_York) unless a strategy explicitly requires extended
    hours.
-   The initial universe will be controlled and modest (suggested 30--50
    liquid instruments), but the final choice between a fixed current
    universe and point-in-time historical constituents remains open.
-   Data providers and redistribution/licensing terms will be evaluated
    before adoption.
-   Free-tier data may have limits, delays, gaps, adjustment
    inconsistencies, or restrictions. It is suitable for prototyping
    only after validation.

## 4. Architectural principles

### 4.1 Modular monolith

One Python codebase and deployable application, divided into modules
with explicit responsibilities. Do not split into services merely to
appear scalable.

### 4.2 Strategy independence

A strategy: - Receives point-in-time market data and permitted
features. - Maintains only its own strategy state. - Emits standardized
target-position intents or signal objects. - Does not submit broker
orders directly. - Does not directly mutate the master portfolio. - Does
not import portfolio or execution implementation modules.

### 4.3 Centralized portfolio and risk control

The portfolio layer translates strategy intents into approved portfolio
targets. Risk controls are applied centrally so that strategies cannot
bypass aggregate exposure, concentration, cash, or buying-power limits.

### 4.4 One authoritative execution/accounting model

Vectorized calculations may be used for fast research screening. The
event-driven simulator is the authoritative model for order timing,
portfolio state, fills, cash, positions, and transaction costs. The two
modes must share definitions and be cross-checked on small deterministic
examples.

### 4.5 Immutable raw data and explicit transformations

Raw provider data is never silently overwritten. Cleaning, adjustment,
resampling, and feature generation produce separate versioned outputs
with lineage metadata.

### 4.6 Reproducibility over convenience

No experiment is considered reproducible unless its inputs,
configuration, strategy version, cost model, and code revision can be
identified.

## 5. High-level architecture

``` text
External Market Data Providers
            |
            v
+------------------------------+
| Data Infrastructure          |
| ingestion / validation       |
| normalization / calendars    |
| storage / loaders             |
+------------------------------+
            |
            v
+------------------------------+
| Feature & Research Layer     |
| transformations / indicators |
| feature pipeline             |
+------------------------------+
            |
            v
+------------------------------+
| Strategy Layer               |
| registry / strategy modules  |
| standardized target intents  |
+------------------------------+
            |
            v
+------------------------------+
| Portfolio Construction       |
| sleeves / aggregation        |
| allocation / constraints     |
+------------------------------+
            |
            v
+------------------------------+
| Risk Layer                   |
| exposure / sizing / limits   |
+------------------------------+
            |
            v
+------------------------------+
| Execution & Simulation       |
| orders / fills / broker port |
+------------------------------+
            |
            v
+------------------------------+
| Analytics & Monitoring       |
| metrics / attribution / logs |
+------------------------------+
```

Backtesting orchestrates historical data, strategy evaluation, portfolio
construction, risk, execution simulation, and accounting. It is not a
separate strategy implementation.

## 6. Module responsibilities

  -----------------------------------------------------------------------
  Module                  Owns                    Must not own
  ----------------------- ----------------------- -----------------------
  `core`                  Domain models, enums,   Provider-specific code
                          clocks, interfaces,     or strategy logic
                          event contracts         

  `data`                  Provider adapters,      Alpha rules or
                          ingestion, validation,  portfolio allocation
                          calendars,              
                          normalization, storage, 
                          loaders                 

  `features`              Causal transformations  Order submission or
                          and reusable features   portfolio mutation

  `strategies`            Strategy state,         Broker connectivity,
                          parameters,             shared capital,
                          signal/target           execution
                          generation              

  `portfolio`             Strategy sleeves,       Provider ingestion or
                          target aggregation,     alpha calculations
                          allocation, accounting  
                          attribution             

  `risk`                  Limits, exposure        Alpha generation
                          checks, position sizing 
                          constraints, drawdown   
                          controls                

  `execution`             Order lifecycle, fill   Strategy-specific
                          models, order manager,  decisions
                          broker adapters         

  `backtesting`           Simulation              A second set of
                          orchestration, event    accounting rules
                          loop, walk-forward      
                          orchestration           

  `analytics`             Performance metrics,    Changing historical
                          diagnostics,            results or strategy
                          attribution, reports    state

  `monitoring`            Structured logs, health Research decisions
                          checks, operational     
                          status                  
  -----------------------------------------------------------------------

## 7. Strategy-to-portfolio contract

### 7.1 Preferred output

Strategies should emit **target-position intents**, not broker orders.
An intent expresses desired exposure and context. The portfolio layer
converts it into an approved target quantity and the execution layer
determines the order.

A conceptual schema:

``` python
@dataclass(frozen=True)
class TargetPositionIntent:
    strategy_id: str
    symbol: str
    timestamp: datetime
    target_weight: float
    valid_until: datetime | None = None
    confidence: float | None = None
    reason: str | None = None
```

The exact schema must be finalized in Phase 1 core domain design.
`target_weight` must have an explicitly documented denominator (for
example, sleeve NAV or master portfolio NAV). Do not mix these
conventions.

Intent rules (v1.1):

-   `target_weight` is a fraction of **sleeve NAV**.
-   `timestamp` is the decision time (UTC). It must be at or after
    `available_at` of every input used.
-   Each emission lists every symbol the strategy holds or wants. `0.0`
    means go flat. Omitting a held symbol is an error and the emission is
    rejected.

### 7.2 Virtual strategy sleeves

Each strategy receives an independent virtual book with: - Allocated
capital or risk budget. - Target positions. - Holdings and cash
ledger. - Realized and unrealized P&L. - Fees and slippage
attribution. - Standalone performance statistics.

The master portfolio owns actual aggregate holdings, cash, buying power,
and risk limits. The sleeves are an attribution and allocation
construct; they do not imply separate brokerage accounts.

### 7.3 Aggregation and conflict handling

For a given symbol, the portfolio layer receives each sleeve's desired
exposure and applies a configured policy. A simple sum is acceptable
only when exposures are expressed on a comparable basis and constraints
are applied afterward.

Example: - Trend sleeve: +5% of its defined capital base in AAPL. -
Mean-reversion sleeve: -2% of its defined capital base in AAPL. -
Momentum sleeve: +4% in MSFT.

It is invalid to blindly calculate `+5% - 2% = +3%` if the two
percentages use different capital bases or risk conventions.

The portfolio layer must: 1. Validate timestamps and intent freshness.
2. Convert sleeve-level targets to a common master-portfolio exposure
basis. 3. Apply strategy budgets and asset-level aggregation rules. 4.
Apply portfolio risk constraints. 5. Produce approved aggregate target
positions. 6. Calculate order deltas relative to actual portfolio state.
7. Preserve sleeve-level ownership for attribution.

Initial v1 policy should be deterministic and simple. Advanced
optimization (risk parity, covariance optimization, alpha weighting) is
deferred until there are multiple independently validated strategies and
sufficient data to estimate inputs robustly.

### 7.4 Order netting and fill attribution

The order manager may net opposing orders in the same instrument to
reduce unnecessary turnover. Netting must not erase sleeve ownership.
Fills, fees, and slippage must be allocated back to sleeves using a
documented deterministic rule. Keep both: - Aggregate
brokerage/portfolio ledger. - Sleeve-level virtual ledgers.

When opposing sleeve orders net internally, the crossed quantity is
booked to both sleeves at the same reference price as the external fill
(or the reference price the fill model would have used if nothing trades
externally). Report the costs saved by netting as a separate line.

## 8. Standalone and combined evaluation

Every strategy must first be evaluated independently using a
standardized standalone account and the same data, calendar, timing, and
cost-model conventions.

Standalone report: - Net and gross return. - Annualized volatility and
Sharpe (with annualization assumptions stated). - Maximum drawdown and
duration. - Turnover. - Exposure and concentration. - Trade count and
holding-period distribution. - Fees, spread, and slippage assumptions. -
Benchmark-relative performance where appropriate. - In-sample,
validation, and out-of-sample results. - Stability across time periods
and market regimes.

Combined portfolio report: - Portfolio-level return, volatility, Sharpe,
drawdown, and turnover. - Strategy contribution to P&L. - Strategy
marginal and component risk contribution where calculable. - Sleeve and
cross-strategy correlations. - Aggregate symbol/sector exposure. - Cash
and buying-power usage. - Netting effects and transaction-cost
allocation.

A strategy can be useful even if its standalone return is modest,
provided it improves the combined portfolio after costs and does not
merely duplicate existing exposure. Conversely, strong standalone
metrics do not guarantee portfolio value.

## 9. Data model and market conventions

### 9.1 Canonical bar fields

Minimum canonical OHLCV bar fields: - `symbol` - `timestamp_start_utc` -
`timestamp_end_utc` - `open` - `high` - `low` - `close` - `volume` -
`timeframe` - `available_at_utc` - `session` or session classification - `source` -
`dataset_version` or ingestion batch identifier

`available_at_utc` is the earliest time a strategy may use the bar: bar
end plus a configured publication lag for that source.

Use explicit schemas and numeric types. Record provider-native
timestamps and timezone interpretation in ingestion metadata where
useful.

### 9.2 Time handling

-   Store canonical timestamps in UTC.
-   Use `America/New_York` for US exchange session logic.
-   Use an exchange calendar, not weekday assumptions, for holidays and
    early closes.
-   Define whether hourly bars are interval-start or interval-end
    labeled.
-   Define bar-close availability and earliest permissible execution
    time.
-   Avoid treating a bar's final close as known before that bar has
    completed.

-   Hourly bars are anchored at the session open (09:30). A normal
    session ends with a 30-minute bar (15:30--16:00); early closes also
    produce a short bar. Check intervals against the exchange calendar,
    not a fixed 60 minutes. Provider bars anchored on the clock hour must
    not be relabeled to fit; rebuild them from finer data or reject them.

### 9.3 Corporate actions and price basis

Distinguish raw/unadjusted prices from split-adjusted and
total-return-adjusted series. Preserve provider adjustment metadata.
Ensure signal calculations, position quantities, dividend cash flows,
and portfolio P&L use a consistent documented convention. Do not
silently mix adjusted prices with executable historical prices.

Store unadjusted bars and a separate corporate-actions table. Compute
adjusted series as of the decision date. Use unadjusted prices for fills,
share counts, commissions and price-level filters. If a provider only
supplies adjusted data, record that as a limitation.

### 9.4 Universe and survivorship

A current list of successful stocks tested backward creates survivorship
bias. The research universe must eventually support point-in-time
membership or explicitly label a fixed-universe study as
survivorship-biased. Universe construction is a separate data problem,
not just a list in a config file.

**Proposed v1 choice:** about 30 liquid ETFs, labeled as
hindsight-selected. Point-in-time index membership with delisted price
history is deferred until a suitable data source is found.

## 10. Technology baseline

**Decided in Phase 1:** `uv` manages one `trader` project. Layers are
subpackages sharing one `pyproject.toml` and `uv.lock`. `core` imports no
other layer, enforced by a test.

**Recorded so far:** Python 3.12, Pydantic, PyYAML, pytest, Ruff.


  -----------------------------------------------------------------------------
  Concern                 Initial choice          Notes
  ----------------------- ----------------------- -----------------------------
  Runtime                 Python 3.12+            Pin exact supported version
                                                  in project config

  Environment/package     `uv`                    Lock dependencies
  manager                                         

  DataFrames              Polars                  Efficient columnar transforms

  Numerics                NumPy                   Numerical primitives

  Statistics              SciPy, Statsmodels      Hypothesis tests and
                                                  diagnostics

  Storage                 Parquet                 Columnar local datasets

  Analytical query        DuckDB                  Query Parquet and local
                                                  research data

  Configuration           YAML + Pydantic         Validated configuration

  Tests                   Pytest                  Unit/integration/regression
                                                  tests

  Lint/format             Ruff                    Consistent code quality

  Charts                  Plotly                  Research diagnostics

  Version control         Git                     Code and configuration
                                                  history

  Experiment tracking     Structured local        Add MLflow only when useful
                          manifests initially     
  -----------------------------------------------------------------------------

Pandas may be used at ecosystem boundaries if a dependency requires it,
but avoid maintaining redundant Pandas and Polars implementations of the
same pipeline.

## 11. Local deployment and resource policy

Prototype v1 runs as a local Python application on Windows. Use a
virtual environment and a `src/` package layout. Store market data
outside version control. Keep notebooks for exploration, but move
validated logic into tested package modules.

32 GB RAM is sufficient for a modest bar-based universe if data is
loaded selectively. Prefer lazy scans and column projection; avoid
duplicating full datasets in memory. Benchmark before optimizing. Do not
introduce distributed infrastructure until profiling demonstrates a real
bottleneck.

Future cloud hosting should run the same package and configuration
contracts. Environment-specific settings (paths, credentials, schedules,
logging sinks) belong outside strategy logic.

## 12. Repository layout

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
│   ├── backtest.yaml
│   └── strategies/
├── data/                       # local only; ignored by Git
│   ├── raw/
│   ├── processed/
│   ├── features/
│   ├── reference/
│   └── manifests/
├── research/
│   ├── notebooks/
│   ├── experiments/
│   └── reports/
├── src/
│   └── trader/
│       ├── core/
│       ├── data/
│       │   ├── providers/
│       │   ├── ingestion/
│       │   ├── validation/
│       │   ├── normalization/
│       │   ├── calendars/
│       │   └── storage/
│       ├── features/
│       ├── strategies/
│       ├── portfolio/
│       ├── risk/
│       ├── execution/
│       │   ├── simulators/
│       │   └── brokers/
│       ├── backtesting/
│       ├── analytics/
│       ├── monitoring/
│       └── cli/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── data/
│   ├── backtesting/
│   └── fixtures/
└── scripts/
```

Create directories as implementation needs them. Do not create dozens of
empty modules just to match a diagram.

## 13. Quality gates

No strategy result is accepted without: - Data provenance and validation
status. - A defined point-in-time information set. - No future data in
features or decisions. - Explicit bar timing and execution timing. -
Transaction-cost assumptions. - Out-of-sample or walk-forward
evaluation. - Robustness checks and parameter sensitivity. -
Reproducible experiment configuration. - A benchmark and relevant risk
metrics. - Clear limitations, including universe survivorship
limitations.

No strategy is promoted to paper trading solely because of a high
backtest Sharpe ratio.

Statistical gates (proposed, agree before the first backtest):

-   Log every backtest variant tried, including failures.
-   Report Sharpe with a confidence interval and the trial count, and
    adjust for multiple testing (for example, Deflated Sharpe Ratio).
-   Reserve the most recent 2 years as a holdout. Open it once per
    hypothesis; after that it no longer counts as out-of-sample.

## 14. Open decisions

These must be decided and recorded before the relevant implementation
depends on them:

1.  Initial universe: fixed 30--50 liquid symbols for pipeline
    development, or point-in-time S&P 500 constituents for historical
    research.
2.  Extended-hours policy: initial recommendation is regular trading
    hours only.
3.  Initial data provider(s), licensing, rate limits, adjustment
    behavior, and historical depth.
4.  Initial benchmark convention (for example, broad-market ETF
    benchmark) and whether dividends are included.
5.  Exact hourly bar labeling and execution assumptions.
6.  Initial portfolio allocation basis: sleeve capital budget versus
    risk budget.
7.  Whether short selling is modeled in v1; if so, borrow availability
    and borrow costs must be acknowledged.

8.  The first hypothesis to test. Until it is chosen, the first vertical
    slice is daily bars only; `1h` stays in the schema.

## 15. Definition of success

The architecture succeeds when: - A new strategy can be added without
modifying data ingestion, portfolio accounting, or execution
internals. - The same strategy can run standalone and as a sleeve in a
combined portfolio. - Results are reproducible from recorded inputs and
configuration. - Data and execution assumptions are inspectable. - The
application runs locally within the available hardware. - The system can
progress to paper trading without replacing its core domain model.
