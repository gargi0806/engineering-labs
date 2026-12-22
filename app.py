"""Authenticated incident-management service for a local lab."""
import os, hmac, sqlite3, uuid
from collections import Counter
from datetime import datetime, timedelta, timezone
from threading import Lock
from contextlib import contextmanager
from typing import Literal
import jwt
from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

class Login(BaseModel):
    username: str
    password: str

class Ticket(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    severity: Literal["low", "medium", "high"]

class Status(BaseModel):
    status: Literal["open", "investigating", "resolved"]

def create_app():
    password = os.environ["LAB_ADMIN_PASSWORD"]
    secret = os.environ["LAB_JWT_SECRET"]
    if len(secret) < 32 or len(password) < 12:
        raise ValueError("Use a 32+ character JWT secret and 12+ character password")
    database = os.getenv("DATABASE_URL", "")
    postgres = database.startswith(("postgresql://", "postgres://"))
    path = os.getenv("SQLITE_PATH", "incidents.db")

    @contextmanager
    def connect():
        if postgres:
            import psycopg
            from psycopg.rows import dict_row
            with psycopg.connect(database, row_factory=dict_row) as db:
                yield db
        else:
            db = sqlite3.connect(path, timeout=10)
            db.row_factory = sqlite3.Row
            try:
                with db: yield db
            finally: db.close()

    def execute(db, query, params=()):
        return db.execute(query.replace("?", "%s") if postgres else query, params)
    with connect() as db:
        execute(db, """CREATE TABLE IF NOT EXISTS incidents (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, severity TEXT NOT NULL,
            status TEXT NOT NULL, created_at TEXT NOT NULL)""")

    app = FastAPI(title="Ops incident lab", version="1.0")
    security = HTTPBearer(auto_error=False)
    metrics = Counter()
    lock = Lock()

    @app.middleware("http")
    async def count_requests(request, call_next):
        response = await call_next(request)
        if request.url.path != "/metrics":
            with lock: metrics[str(response.status_code)] += 1
        return response

    def authenticate(credentials: HTTPAuthorizationCredentials | None = Depends(security)):
        if credentials is None:
            raise HTTPException(401, "Bearer token required")
        try:
            payload = jwt.decode(credentials.credentials, secret, algorithms=["HS256"],
                                 options={"require": ["exp", "sub"]})
            if payload["sub"] != "admin": raise jwt.InvalidTokenError()
        except jwt.InvalidTokenError:
            raise HTTPException(401, "Invalid or expired token")

    @app.get("/health")
    def health():
        try:
            with connect() as db: execute(db, "SELECT 1")
        except Exception:
            raise HTTPException(503, "Database unavailable")
        return {"status": "ok"}

    @app.get("/metrics", response_class=PlainTextResponse)
    def prometheus():
        with lock:
            lines = ['# HELP lab_http_requests_total HTTP responses by status code',
                     '# TYPE lab_http_requests_total counter']
            lines.extend(f'lab_http_requests_total{{status="{code}"}} {count}'
                         for code, count in sorted(metrics.items()))
            return "\n".join(lines) + "\n"

    @app.post("/token")
    def token(login: Login):
        if login.username != "admin" or not hmac.compare_digest(login.password.encode(), password.encode()):
            raise HTTPException(401, "Invalid credentials")
        expires = datetime.now(timezone.utc) + timedelta(minutes=30)
        return {"access_token": jwt.encode({"sub": "admin", "exp": expires}, secret,
                                          algorithm="HS256"), "token_type": "bearer"}

    @app.get("/incidents", dependencies=[Depends(authenticate)])
    def list_incidents():
        with connect() as db:
            return [dict(row) for row in execute(db, "SELECT * FROM incidents ORDER BY created_at DESC").fetchall()]

    @app.post("/incidents", status_code=201, dependencies=[Depends(authenticate)])
    def create(ticket: Ticket):
        data = (str(uuid.uuid4()), ticket.title, ticket.severity, "open",
                datetime.now(timezone.utc).isoformat())
        with connect() as db: execute(db, "INSERT INTO incidents VALUES (?, ?, ?, ?, ?)", data)
        return dict(zip(("id", "title", "severity", "status", "created_at"), data))

    @app.patch("/incidents/{incident_id}", dependencies=[Depends(authenticate)])
    def update(incident_id: str, status: Status):
        with connect() as db:
            changed = execute(db, "UPDATE incidents SET status = ? WHERE id = ?",
                              (status.status, incident_id)).rowcount
            if not changed: raise HTTPException(404, "Incident not found")
            return dict(execute(db, "SELECT * FROM incidents WHERE id = ?", (incident_id,)).fetchone())
    return app
