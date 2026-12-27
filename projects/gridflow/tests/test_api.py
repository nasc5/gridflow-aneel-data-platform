import sqlite3
from fastapi.testclient import TestClient
from projects.gridflow.app.main import app
import projects.gridflow.app.main as api

def test_health_and_database_readiness(tmp_path, monkeypatch):
    db=tmp_path/'gridflow.sqlite3'
    monkeypatch.setattr(api,'DB',db)
    with TestClient(app) as client:
        assert client.get('/health').status_code==200
        assert client.get('/ready').status_code==503
        with sqlite3.connect(db) as con:
            con.execute('create table gd_projects(project_id text, reference_month text)')
        ready=client.get('/ready')
        assert ready.status_code==200 and ready.json()['status']=='ready'
