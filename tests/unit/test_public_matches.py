"""Public fan contract, with a controlled session standing in for PostgreSQL."""

from contextlib import contextmanager
from datetime import datetime, timezone
from types import SimpleNamespace
from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy.dialects import postgresql

from api import main


MATCH_ID = UUID("00000000-0000-0000-0000-000000000101")


def _client(monkeypatch, rows=(), error=None):
    statements = []

    class Session:
        def execute(self, statement):
            statements.append(str(statement.compile(dialect=postgresql.dialect())))
            if error:
                raise error
            return SimpleNamespace(all=lambda: rows)

        def add(self, value):
            pass

    @contextmanager
    def session():
        yield Session()

    monkeypatch.setattr(main, "get_sync_session", session)
    return TestClient(main.app), statements


def test_public_match_contract_uses_joined_real_columns(monkeypatch):
    updated = datetime(2026, 10, 30, 19, 45, tzinfo=timezone.utc)
    kickoff = datetime(2026, 10, 31, 21, 0, tzinfo=timezone.utc)
    row = SimpleNamespace(
        id=MATCH_ID, competition_name="Liga Profesional", season_name="2026",
        home_team_name="River Plate", away_team_name="Boca Juniors",
        kickoff_time=kickoff, status="scheduled", home_score=None,
        away_score=None, updated_at=updated,
    )
    client, statements = _client(monkeypatch, [row])
    response = client.get("/v1/public/matches")

    assert response.status_code == 200
    assert response.json() == {
        "count": 1,
        "items": [{
            "id": str(MATCH_ID), "competition_name": "Liga Profesional",
            "season_name": "2026", "home_team_name": "River Plate",
            "away_team_name": "Boca Juniors", "kickoff_time": kickoff.isoformat(),
            "status": "scheduled", "home_score": None, "away_score": None,
            "updated_at": updated.isoformat(),
        }],
    }
    assert "JOIN teams" in statements[0]
    assert "JOIN seasons" in statements[0]
    assert "JOIN competitions" in statements[0]
    assert "LIMIT" in statements[0]


def test_public_matches_empty(monkeypatch):
    client, _ = _client(monkeypatch)
    assert client.get("/v1/public/matches").json() == {"count": 0, "items": []}


def test_public_matches_db_error_is_sanitized(monkeypatch):
    client, _ = _client(monkeypatch, error=RuntimeError("secret database connection"))
    response = client.get("/v1/public/matches")
    assert response.status_code == 503
    assert response.json() == {"detail": "No se pudieron cargar los partidos."}


def test_public_matches_limit_validation(monkeypatch):
    client, _ = _client(monkeypatch)
    assert client.get("/v1/public/matches?limit=0").status_code == 422
    assert client.get("/v1/public/matches?limit=101").status_code == 422


def test_fan_page_is_separate_and_serves_own_assets(monkeypatch):
    client, _ = _client(monkeypatch)
    page = client.get("/fan")
    assert page.status_code == 200
    assert "La fecha" in page.text
    assert "/v1/public/matches" in client.get("/fan/app.js").text
    assert client.get("/fan/styles.css").status_code == 200
    assert client.get("/fan/unknown.txt").status_code == 404
