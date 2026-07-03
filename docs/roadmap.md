# Roadmap

Delphi is built in sequenced phases. Each phase is shippable and builds on the previous one's
architecture. **Phase 1 (this repository) is complete.** No analytics exist yet — by design.

## Phase 1 — Engineering foundation ✅

- Clean Architecture modular monolith (backend) + feature-first SPA (frontend)
- Typed configuration, structured logging, centralised error handling
- Async PostgreSQL + Redis connection management with health probes
- Versioned API (`/`, `/health`, `/api/v1/health`, `/api/v1/version`)
- Docker + Compose (health-gated startup), GitHub Actions CI
- Ruff, Black, MyPy, Pytest, ESLint, Prettier, Vitest, pre-commit
- Documentation

## Phase 2 — Identity & workspaces

- Authentication (sessions/JWT), users, roles
- Workspace management and membership
- First real ORM models + Alembic migrations

## Phase 3 — Data ingestion & profiling

- Dataset upload and storage
- Automated data profiling (types, distributions, missingness, cardinality)
- DuckDB/Polars-backed columnar processing

## Phase 4 — Exploration & statistics

- Exploratory data analysis
- Descriptive & inferential statistics (hypothesis tests, correlations, effect sizes)

## Phase 5 — Causal inference

- Causal graph specification (DAGs)
- Effect estimation (adjustment, matching, IPW, DiD, IV) via Statsmodels/SciPy
- Assumption checks and sensitivity analysis — fully transparent

## Phase 6 — Counterfactual simulation

- "What if we change X?" intervention modelling
- Scenario comparison and uncertainty quantification

## Phase 7 — Recommendations

- Decision-science layer turning estimates into ranked, defensible actions
- Explicit assumptions, expected value, and risk

## Phase 8 — Reporting & explanation

- Executive reporting and interactive dashboards (Plotly / Apache ECharts)
- Natural-language explanation layer (LLM **explains** results; never replaces the math)

## Phase 9 — Operations

- Deployment (Vercel / Railway / Neon), monitoring, and observability hardening

> Design principle throughout: the analytical core stays statistically rigorous and transparent.
> LLMs are an explanation convenience, not a source of truth.
