# Engineering Labs architecture

This is a learning environment. The diagram describes the optional local Docker Compose stack; it is not a deployed architecture.

```mermaid
flowchart LR
    U[Local developer] -->|HTTP localhost:8000| A[FastAPI incident service]
    A -->|SQL| DB[(PostgreSQL)]
    A -. local test mode .-> L[(SQLite)]
    P[Prometheus] -->|Scrape /metrics| A
    G[Grafana] -->|PromQL| P
    C[CI: unit tests + image build] --> A
```

## Responsibilities

- **FastAPI:** login, JWT authentication, incident creation/listing/status updates, health and HTTP status metrics.
- **Database:** SQLite by default for local development; PostgreSQL is optional in Compose. SQL statements use parameters for user-supplied values.
- **Prometheus/Grafana:** the optional stack scrapes metrics and provides an importable dashboard configuration.
- **Quality checks:** Python unit/integration tests and optional Playwright HTTP/browser smoke tests.
- **Deployment examples:** Docker Compose, a single-replica Kubernetes manifest and Jenkins build/test pipeline.
- **Independent examples:** Linux health monitoring, simulated Lex appointment flow and bounded recovery watchdog.

## Security boundary and limitations

The Compose ports bind to loopback. The demo uses a single admin account, short-lived signed tokens and environment variables for credentials. It is not designed to be exposed publicly. There is no production-grade identity provider, TLS termination, rate limiter, multi-tenant authorization, backup plan or high availability. Kubernetes and the monitoring stack remain optional examples; they have not been integration-tested here.

[API quickstart](api-quickstart.md) | [Verified CI run](https://github.com/gargi0806/engineering-labs/actions/runs/51146253176)
