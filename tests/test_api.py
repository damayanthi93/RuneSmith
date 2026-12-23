"""Tests for the RuneSmith FastAPI endpoints."""

import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture(autouse=True)
def reset_generated_quests():
    main.generated_quests.clear()
    yield
    main.generated_quests.clear()


@pytest.fixture
def client():
    return TestClient(main.app)


def test_generate_valid_quest(client):
    response = client.post("/generate-quest", json={"theme": "heist", "difficulty": 2})
    assert response.status_code == 200
    assert response.json()["theme"] == "heist"
    assert response.json()["difficulty"] == 2
    assert "quest" in response.json()
    assert isinstance(response.json()["quest"], str)


@pytest.mark.parametrize("difficulty", [1, 5])
def test_generate_valid_boundary_difficulty(client, difficulty):
    response = client.post(
        "/generate-quest",
        json={"theme": "dungeon", "difficulty": difficulty},
    )
    assert response.status_code == 200
    assert response.json()["difficulty"] == difficulty


@pytest.mark.parametrize(
    "payload",
    [
        {"theme": "space", "difficulty": 2},
        {"theme": "forest", "difficulty": 0},
        {"theme": "forest", "difficulty": 6},
        {"theme": "", "difficulty": 2},
        {"theme": "forest", "difficulty": ""},
        {"theme": "", "difficulty": ""},
        {"theme": "forest"},
        {"difficulty": 2},
        {"theme": "forest", "difficulty": "abc"},
        {"theme": "forest", "difficulty": 2.5},
        {"theme": None, "difficulty": None},
    ],
)
def test_invalid_inputs_return_400(client, payload):
    response = client.post("/generate-quest", json=payload)
    assert response.status_code == 400
    assert "detail" in response.json()


def test_empty_inputs_have_exact_required_message(client):
    response = client.post(
        "/generate-quest",
        json={"theme": "", "difficulty": ""},
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Both theme and difficulty are required."


def test_unsupported_theme_lists_supported_themes(client):
    response = client.post(
        "/generate-quest",
        json={"theme": "space", "difficulty": 2},
    )
    assert response.status_code == 400
    assert "forest, heist, dragon, dungeon, mystery" in response.json()["detail"]


def test_invalid_difficulty_explains_range(client):
    response = client.post(
        "/generate-quest",
        json={"theme": "forest", "difficulty": 6},
    )
    assert response.status_code == 400
    assert "1 to 5" in response.json()["detail"]


def test_last_quests_returns_newest_first(client):
    client.post("/generate-quest", json={"theme": "forest", "difficulty": 1})
    client.post("/generate-quest", json={"theme": "dragon", "difficulty": 4})

    quests = client.get("/last-quests").json()
    assert len(quests) == 2
    assert quests[0]["theme"] == "dragon"
    assert quests[1]["theme"] == "forest"


def test_last_quests_returns_empty_list_when_history_is_empty(client):
    assert client.get("/last-quests").json() == []


def test_last_quests_never_returns_more_than_five(client):
    for difficulty in range(1, 6):
        client.post(
            "/generate-quest",
            json={"theme": "dungeon", "difficulty": difficulty},
        )
    client.post("/generate-quest", json={"theme": "mystery", "difficulty": 2})
    client.post("/generate-quest", json={"theme": "heist", "difficulty": 3})

    assert len(client.get("/last-quests").json()) == 5


def test_health_check(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "running" in response.json()["message"].lower()
