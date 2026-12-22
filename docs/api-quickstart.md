# Local API walkthrough

Install dependencies in the repository directory, then set the two required environment variables privately. The password needs 12+ characters, and the JWT signing secret needs 32+ characters. Use fresh local secrets; never commit or share them. Run:

```bash
python -m pip install -r requirements.txt
uvicorn app:create_app --factory
```

Visit `http://127.0.0.1:8000/docs` for the OpenAPI explorer.

| Method/path | Request body | Expected result |
| --- | --- | --- |
| GET /health | None | 200; database connectivity check |
| GET /metrics | None | 200; Prometheus response counters |
| POST /token | username and password | 200; signed bearer token, or 401 if rejected |
| GET /incidents | Bearer token | 200; incident list |
| POST /incidents | title and severity | 201; created incident |
| PATCH /incidents/{incident_id} | status | 200; updated incident, or 404 if not found |

## Example request sequence (local Swagger UI)

1. Submit POST /token with username `admin` and your locally configured password.
2. Copy the returned access token into the authorization dialog. Keep the token private.
3. Create a fictional incident with title `Demo: high memory use` and severity `medium`.
4. List incidents. Copy the returned incident identifier.
5. Patch that identifier to status `investigating`, then `resolved`.
6. Review /metrics. Tokens expire after 30 minutes.

Use only fictional data. The expected responses are API behavior, not captured screenshots or a production demonstration.

## Repeatable validation

```bash
python -m unittest discover -s tests -v
```

For optional live endpoint tests, start the API, install Playwright Chromium if testing browser UI, and set `LAB_BASE_URL=http://127.0.0.1:8000`. See the main README for environment details. The previous local Chromium attempt could not launch because the executable was missing; the separately executed Playwright HTTP request test passed.
