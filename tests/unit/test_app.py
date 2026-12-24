def test_healthz(client):
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_readyz_and_version(client):
    res = client.get("/version")
    assert res.status_code == 200
    body = res.get_json()
    assert body["version"] == "test-1.0"
    assert body["commit"] == "abc123"


def test_index_lists_seed_items(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"canary-web" in res.data


def test_create_and_delete_item(client):
    res = client.post("/api/items", json={"name": "canary-checkout", "channel": "canary"})
    assert res.status_code == 201
    item_id = res.get_json()["item"]["id"]

    names = [i["name"] for i in client.get("/api/items").get_json()["items"]]
    assert "canary-checkout" in names

    assert client.delete(f"/api/items/{item_id}").status_code == 200
    assert client.delete(f"/api/items/{item_id}").status_code == 404


def test_create_validates_name(client):
    assert client.post("/api/items", json={}).status_code == 400
    assert client.post("/api/items", json={"name": "  "}).status_code == 400


def test_work_and_metrics(client):
    assert client.get("/work?q=hello").get_json()["echoed"] == "hello"
    res = client.get("/metrics")
    assert res.status_code == 200
    assert "canaryloop_http_requests_total" in res.get_data(as_text=True)
