def test_list_services_empty(client):
    res = client.get("/services")
    assert res.status_code == 200
    assert res.json() == []


def test_list_services_with_data(client, seeded_command):
    res = client.get("/services")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["slug"] == "linux"


def test_list_commands_for_service(client, seeded_command):
    res = client.get("/services/linux/commands")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 1
    assert data[0]["command"] == "chmod 755 script.sh"


def test_list_commands_unknown_service_404(client):
    res = client.get("/services/does-not-exist/commands")
    assert res.status_code == 404


def test_get_command_by_id(client, seeded_command):
    res = client.get(f"/commands/{seeded_command.id}")
    assert res.status_code == 200
    assert res.json()["short_description"] == "Change file permissions"


def test_get_command_not_found(client):
    res = client.get("/commands/999999")
    assert res.status_code == 404