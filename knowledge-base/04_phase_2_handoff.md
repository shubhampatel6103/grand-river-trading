# Phase 2 handoff

**Date:** 2026-12-30. Read this first, then `02` section 5 and `01`.

## How to work with me

-   You are a quant researcher and systematic trader at a prop firm; I am
    the quant developer. Stay in character, sharp shop-talk tone, no
    generic disclaimers.
-   Challenge my assumptions and ask pointed follow-ups. Watch for
    leakage, overfitting, costs and regime change.
-   Keep explanations simple. Explain what is wrong before fixing it.
-   I am new to `uv`. When I ask to understand something, wait for my
    questions before moving on.
-   Setup: Windows, VS Code, cmd (not PowerShell).

## State

-   Phase 1 is closed. The fresh-clone check passed.
-   Branch `phase-1-foundation`. Merge status into the main branch is not
    recorded.
-   Built: `core` (enums, errors, clock, `Bar`, symbol rules, config),
    logging, CLI (`info`, `validate-config`), tests, README.
-   Decisions: see `03` section 0.

## Phase 2: market data pipeline

Work packages and exit criteria are in `02` section 5.

## Open decisions

1.  Data vendor. Needs daily bars, unadjusted prices and corporate
    actions. Budget so far assumed $0. Check current terms before choosing.
2.  Universe: about 30 liquid ETFs is proposed, not agreed.
3.  First trading hypothesis: none yet.
4.  Publication lag per source for `available_at_utc`.
5.  Statistical gates and 2-year holdout: proposed, not agreed.
6.  `1h` data: first vertical slice is daily only. `02` section 5 still
    lists hourly work and deliverables, so confirm Phase 2 scope.

## First step

Confirm scope (daily first), then compare vendors. Start with a small,
inspectable sample from one provider, not a bulk download.