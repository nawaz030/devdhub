import time


def test_search_matches_command_text(client, seeded_command):
    # The trigger runs on INSERT, but ts_rank needs the row committed/visible; seeded_command already committed.
    res = client.get("/search", params={"q": "change file permissions"})
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 1
    assert data[0]["command"] == "chmod 755 script.sh"
    assert data[0]["service_name"] == "Linux"
    assert data[0]["category_name"] == "Permissions"


def test_search_no_match_returns_empty(client, seeded_command):
    res = client.get("/search", params={"q": "kubernetes helm chart"})
    assert res.status_code == 200
    assert res.json() == []


def test_search_missing_query_422(client):
    res = client.get("/search")
    assert res.status_code == 422


def test_search_filtered_by_service(client, seeded_command):
    res = client.get("/search", params={"q": "permissions", "service": "linux"})
    assert res.status_code == 200
    assert len(res.json()) >= 1

    res_wrong_service = client.get("/search", params={"q": "permissions", "service": "docker"})
    assert res_wrong_service.status_code == 200
    assert res_wrong_service.json() == []