# Engineering Labs — cloud, DevOps, backend & QA

An original portfolio practice project combining a small authenticated incident API with reusable infrastructure and testing examples.

| Area | Implementation |
| --- | --- |
| Backend | FastAPI, JWT, SQLite local mode, optional PostgreSQL |
| QA | Python integration tests plus Playwright live-endpoint smoke test |
| Automation | GitHub Actions and Jenkins test/build pipelines |
| Deployment | Docker Compose and local Kubernetes example |
| Observability | Prometheus metrics, Grafana datasource and importable dashboard |
| Linux | Read-only CPU/memory/disk health check with threshold exit status |
| Lex | Local mock of appointment rescheduling with slot elicitation and confirmation |
| Edge | Watchdog state simulation with bounded recovery retry/backoff |

## Architecture and delivery workflow

![Local FastAPI service architecture with alternative SQLite and PostgreSQL storage, Prometheus and Grafana](docs/visuals/service-architecture.svg)

Optional local Compose design; the full stack has not been integration-tested.

![CI workflow: push or pull request, dependencies, automated tests, Docker image build, no deployment](docs/visuals/ci-pipeline.svg)

The [verified CI run](https://github.com/gargi0806/engineering-labs/actions/runs/51146253176) passed its automated test and Docker build steps. Diagram sources: [architecture](docs/visuals/service-architecture.dot) and [CI flow](docs/visuals/ci-pipeline.dot).

## Documentation and source

- [Architecture and security boundary](docs/architecture.md)
- [API quickstart and endpoint reference](docs/api-quickstart.md)
- [FastAPI app](app.py), [automated tests](tests/), [local Compose stack](compose.yml)
- [Kubernetes demo](k8s/demo.yml), [Jenkinsfile](Jenkinsfile), [GitHub Actions](.github/workflows/ci.yml)
- [Monitoring configuration](monitoring/) and [practice examples](examples/)

## Local execution

Use Python 3.12. Install dependencies and run:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python examples/edge_recovery.py
python examples/healthcheck.py
```

To run the API, set a strong local LAB_ADMIN_PASSWORD (12+ characters) and LAB_JWT_SECRET (32+ characters) in your environment, then use `uvicorn app:create_app --factory`. Access http://127.0.0.1:8000/docs locally. POST /token (admin and your password), use the bearer token to create, list and update incidents. Do not expose this demo to public networks. Single-user demo auth is not production identity management.

For a live browser smoke test, use `playwright install chromium`, start the API, then set LAB_BASE_URL=http://127.0.0.1:8000 and run `python -m unittest discover -s tests -p test_browser.py -v`.

## Optional stack

Copy .env.example to .env and replace all placeholders with strong local secrets. Run `docker compose up --build`. All exposed ports bind to loopback. Use Grafana at port 3000 and import monitoring/dashboard.json; Prometheus at port 9090 scrapes the API. Stop with `docker compose down`. Data is retained in a named PostgreSQL volume. Use only test data.

For Kubernetes, build ops-lab:local, load it into the local cluster, create incident-api-secret with the two required LAB variables, and apply k8s/demo.yml. This deliberately uses a single replica and ephemeral SQLite by default. Set DATABASE_URL via secret for external PostgreSQL. No cloud cluster is required or provisioned.

## Provenance and validation

New educational implementation, not an original research artifact. Lex uses simulated events and fictional appointments; no AWS Bot/Lambda was deployed. The edge watchdog is a deterministic simulation, not an implementation or evaluation of the earlier edge-AI paper. QA exercises this lab; the existing coffee shop project has separate local smoke tests in its own repository. Eight local integration/unit tests passed; the live Playwright HTTP test passed. The Chromium browser smoke test could not launch in the preparation environment because the executable was missing. The [GitHub Actions CI run](https://github.com/gargi0806/engineering-labs/actions/runs/51146253176) passed the automated test step and Docker image build. The full Docker Compose stack, Kubernetes, Jenkins and PostgreSQL integration have not been runtime-tested. No actual AWS infrastructure, secrets or private assessment files are included.
