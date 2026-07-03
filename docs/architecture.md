# Architecture

This document explains how Delphi is structured and, more importantly, **why**. It is the
reference every contributor should read before adding a module.

## Guiding principles

1. **Statistical rigor over LLM magic.** The analytical core is deterministic, testable, and
   explainable. LLMs are confined to a future explanation layer that narrates results.
2. **Clean Architecture with an inward-only dependency rule.** Business logic never depends on
   frameworks or I/O.
3. **Modular monolith, not microservices (yet).** One deployable unit keeps operations simple.
   Clean boundaries mean a module can be extracted into a service later without a rewrite.
4. **Maintainability over cleverness.** Written as if 20 engineers will maintain it for five years.

## Why a modular monolith

Microservices introduce network partitions, distributed transactions, versioned contracts, and
heavy operational tooling. None of that buys us anything while the product is a single analytics
engine with shared data. A modular monolith gives us:

- Atomic refactors across the API contract and its consumers.
- Simple local development (`docker compose up`).
- One CI pipeline and one deploy.

The layered boundaries below are the insurance policy: if one module (say, the simulation engine)
ever needs independent scaling, its ports/adapters seam already exists.

## The layers

Dependencies point **inward only**. An arrow means "may import".

```
Presentation ──▶ Application ──▶ Domain ◀── Infrastructure
      │                │            ▲             │
      └────────────────┴────────────┴─────────────┘
                    Core / Shared (cross-cutting)
```

### Domain (`app/domain`)
Pure Python. Entities, value objects, and **repository interfaces (ports)**. No FastAPI, no
SQLAlchemy, no Redis. This is the most stable, most tested layer. Example: `HealthProbe` (a port)
and the `SystemHealth` value object.

### Application (`app/application`)
Orchestrates domain logic into **use-cases** (interactors). Depends on the domain and on
abstractions only. Example: `CheckSystemHealthUseCase` runs a set of `HealthProbe`s concurrently
with per-probe timeouts and aggregates the result. DTOs here are plain dataclasses — deliberately
framework-free.

### Infrastructure (`app/infrastructure`)
The only layer allowed to import third-party I/O libraries. Implements domain ports and manages
technical lifecycles: the async SQLAlchemy engine/session, the Redis client, and the concrete
`DatabaseHealthProbe` / `RedisHealthProbe`.

### Presentation (`app/presentation`)
The HTTP delivery mechanism (FastAPI). Routers, middleware, Pydantic request/response schemas,
centralised exception handlers, and the **composition root** (`api/deps.py`) that wires ports to
adapters. Contains no business logic.

### Core & Shared (`app/core`, `app/shared`)
Cross-cutting concerns used by every layer:
- `core/config.py` — typed, validated settings (Pydantic).
- `core/logging.py` — structured logging (structlog).
- `shared/exceptions` — the `DelphiError` hierarchy.
- `shared/utils` — dependency-free helpers.

> **Deliberate deviation from a "textbook" layout:** `config` and `logging` are placed in `core/`
> rather than `infrastructure/`. They are consumed by *every* layer including `main.py`
> (the composition root). Nesting them under `infrastructure` would imply inner layers depend on
> infrastructure — violating the dependency rule. `core/` is the standard home for framework-agnostic
> cross-cutting primitives.

## Dependency injection

FastAPI's `Depends` is our DI container. The pattern:

1. **Domain** declares an abstract port (`abc.ABC`).
2. **Infrastructure** implements it.
3. **`presentation/api/deps.py`** (composition root) constructs implementations from the
   long-lived objects on `app.state` and provides them to routers.

Because routers depend on *provider results*, not concrete classes, tests inject fakes via
`app.dependency_overrides` — see `tests/integration/test_health_endpoint.py`.

## Application lifecycle

`app/main.py` uses the ASGI **lifespan** protocol. On startup it constructs the `Database` and
`RedisCache` (which own connection pools) and stores them on `app.state`; on shutdown it disposes
them. This makes resource ownership explicit and leak-free.

## Request lifecycle & observability

`RequestContextMiddleware` (pure ASGI) assigns/propagates an `X-Request-ID`, binds it into the
structlog context so every log line for the request carries it, emits one structured access log,
and echoes the id in the response header. Logs render as coloured console output in development and
JSON in production (`DELPHI_LOG_FORMAT`).

## Error handling

Inner layers raise semantic errors (`DelphiError` subclasses: `NotFoundError`, `ValidationError`,
…) that carry a stable `code` and HTTP status. Centralised handlers in
`presentation/errors/handlers.py` map every failure — application errors, request validation, and
unexpected exceptions — into one JSON envelope:

```json
{ "error": { "code": "not_found", "message": "…", "details": {}, "request_id": "…" } }
```

## Health model (the reference vertical slice)

Health checking is implemented across all four layers to serve as a copyable template:

```
domain.HealthProbe (port) ─ implemented by ─ infrastructure.{Database,Redis}HealthProbe
         ▲                                              │
application.CheckSystemHealthUseCase ◀── deps.py wires ─┘
         ▲
presentation /api/v1/health  → 200 (ready) or 503 (unhealthy)
```

- `GET /health` — **liveness** (no I/O; unversioned for stable infra probes).
- `GET /api/v1/health` — **readiness** (probes datastores; versioned).

## API versioning

Business endpoints live under `/api/v1`. A future `v2` is added as a sibling router mounted in
parallel, so existing clients are never broken. Operational endpoints (`/`, `/health`) are
intentionally unversioned.

## Frontend architecture

The SPA is **feature-first**: shared primitives in `components/` and `lib/`, cross-cutting
providers in `app/providers`, and future capabilities as self-contained modules under `features/`.
Server state is owned by **TanStack Query** via a typed API client (`services/api`); the app never
hand-rolls fetch/loading/error state. See [`frontend/README.md`](../frontend/README.md).
