# trader

Systematic trading platform (modular monolith). Design documents are in the
knowledge base.

## Setup (Windows, cmd)

Requires Git and [uv](https://docs.astral.sh/uv/). Python 3.12 is pinned in `.python-version`.

    uv sync --locked

## Commands

Run from the repo root.

    uv run trader --help
    uv run trader info
    uv run trader validate-config --config configs/base.yaml
    uv run pytest
    uv run ruff check .

## Layout and boundaries

- `core`: domain types, clock, config, errors. Imports no other `trader` subpackage (tested).
- `monitoring`: logging. Used by the CLI.
- `cli`: wires config and logging together.

## Conventions

- Timestamps are timezone-aware and stored in UTC. Exchange time is `America/New_York`.
- Symbols are uppercase with a dot for share class (`BRK.B`).
- A bar may be used only from `available_at_utc`.
- `--config` points to `base.yaml`; `data.yaml`, `portfolio.yaml` and `backtest.yaml`
  are read from the same folder.

## Current limitations

- No market data, strategies, backtester, portfolio logic or broker connection.
- Bars are not checked against the exchange calendar (Phase 2).
- Logs go to the console only. `data_dir` and `log_dir` are not used yet.
- No environment variable overrides.
- Data, strategy and execution interfaces are added when first needed.
