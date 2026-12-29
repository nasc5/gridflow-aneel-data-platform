import sqlite3

from fastapi.testclient import TestClient

import projects.gridflow.app.main as api
from projects.gridflow.app.main import app


def test_health_and_database_readiness(tmp_path, monkeypatch):
    db = tmp_path / "gridflow.sqlite3"
    monkeypatch.setattr(api, "DB", db)
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/ready").status_code == 503
        with sqlite3.connect(db) as con:
            con.execute("create table gd_projects(project_id text, reference_month text)")
        ready = client.get("/ready")
        assert ready.status_code == 200 and ready.json()["status"] == "ready"


def test_municipality_pagination(tmp_path, monkeypatch):
    db = tmp_path / "gridflow.sqlite3"
    monkeypatch.setattr(api, "DB", db)
    with sqlite3.connect(db) as con:
        con.execute(
            "create table gd_projects(project_id text, reference_month text, state text, municipality text, capacity_kw real)"
        )
        con.executemany(
            "insert into gd_projects values(?,?,?,?,?)",
            [
                ("p1", "2026-01", "PB", "Joao Pessoa", 10.0),
                ("p2", "2026-01", "PB", "Campina Grande", 20.0),
                ("p3", "2026-01", "PB", "Patos", 30.0),
                ("p4", "2026-01", "PE", "Recife", 40.0),
            ],
        )
    with TestClient(app) as client:
        first = client.get("/municipalities?state=PB&limit=2&offset=0")
        second = client.get("/municipalities?state=PB&limit=2&offset=2")
        assert first.status_code == 200 and second.status_code == 200
        assert len(first.json()["items"]) == 2 and len(second.json()["items"]) == 1
        assert first.json()["pagination"]["total"] == 3
        assert first.json()["pagination"]["has_more"] is True
        assert second.json()["pagination"]["has_more"] is False
