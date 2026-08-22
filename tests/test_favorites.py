def test_create_favorite(client, seeded_command):
    res = client.post("/favorites", json={"session_id": "session-abc", "command_id": seeded_command.id})
    assert res.status_code == 201
    assert res.json()["session_id"] == "session-abc"


def test_create_favorite_unknown_command_404(client):
    res = client.post("/favorites", json={"session_id": "session-abc", "command_id": 999999})
    assert res.status_code == 404


def test_create_favorite_idempotent(client, seeded_command):
    payload = {"session_id": "session-abc", "command_id": seeded_command.id}
    first = client.post("/favorites", json=payload)
    second = client.post("/favorites", json=payload)
    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] == second.json()["id"]  # same row, no duplicate


def test_list_favorites(client, seeded_command):
    client.post("/favorites", json={"session_id": "session-xyz", "command_id": seeded_command.id})
    res = client.get("/favorites/session-xyz")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["command"]["command"] == "chmod 755 script.sh"


def test_remove_favorite(client, seeded_command):
    client.post("/favorites", json={"session_id": "session-del", "command_id": seeded_command.id})
    res = client.delete(f"/favorites/session-del/{seeded_command.id}")
    assert res.status_code == 204

    res_list = client.get("/favorites/session-del")
    assert res_list.json() == []


def test_remove_favorite_not_found(client):
    res = client.delete("/favorites/no-such-session/1")
    assert res.status_code == 404