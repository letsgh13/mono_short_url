import sqlite3
from contextlib import closing

import main


def test_create_and_redirect(client):
    r = client.post("/links", json={"url": "https://example.com/dluga/sciezka"})
    assert r.status_code == 201
    code = r.json()["code"]
    assert len(code) == 4

    r = client.get(f"/r/{code}", follow_redirects=False)
    assert r.status_code == 307
    assert r.headers["location"] == "https://example.com/dluga/sciezka"


def test_unknown_code_returns_404(client):
    assert client.get("/r/nope", follow_redirects=False).status_code == 404
    assert client.get("/links/nope/stats").status_code == 404


def test_invalid_url_returns_422(client):
    assert client.post("/links", json={"url": "to nie jest url"}).status_code == 422


def test_click_counter(client):
    code = client.post("/links", json={"url": "https://example.com"}).json()["code"]
    assert client.get(f"/links/{code}/stats").json()["clicks"] == 0
    client.get(f"/r/{code}", follow_redirects=False)
    client.get(f"/r/{code}", follow_redirects=False)
    assert client.get(f"/links/{code}/stats").json()["clicks"] == 2


def test_link_is_persisted_in_sqlite(client, db_path):
    code = client.post("/links", json={"url": "https://example.com/"}).json()["code"]
    with closing(sqlite3.connect(db_path)) as conn:
        row = conn.execute("SELECT url, clicks FROM links WHERE code = ?", (code,)).fetchone()
    assert row == ("https://example.com/", 0)


def test_code_collision_is_retried(client, monkeypatch):
    codes = iter(["aaaa", "aaaa", "bbbb"])
    monkeypatch.setattr(main, "generate_code", lambda length: next(codes))
    first = client.post("/links", json={"url": "https://example.com/1"}).json()["code"]
    second = client.post("/links", json={"url": "https://example.com/2"}).json()["code"]
    assert (first, second) == ("aaaa", "bbbb")


def test_gives_up_after_too_many_collisions(client, monkeypatch):
    monkeypatch.setattr(main, "generate_code", lambda length: "zzzz")
    assert client.post("/links", json={"url": "https://example.com/1"}).status_code == 201
    assert client.post("/links", json={"url": "https://example.com/2"}).status_code == 503


def test_delete_existing_link_returns_204_without_body(client):
    code = client.post("/links", json={"url": "https://example.com/1"}).json()["code"]
    r = client.delete(f"/links/{code}")
    assert r.status_code == 204
    assert r.content == b""


def test_redirect_after_delete_returns_404(client):
    code = client.post("/links", json={"url": "https://example.com/1"}).json()["code"]
    client.delete(f"/links/{code}")
    assert client.get(f"/r/{code}", follow_redirects=False).status_code == 404


def test_stats_after_delete_returns_404(client):
    code = client.post("/links", json={"url": "https://example.com/1"}).json()["code"]
    client.delete(f"/links/{code}")
    assert client.get(f"/links/{code}/stats").status_code == 404


def test_delete_keeps_other_links(client):
    code = client.post("/links", json={"url": "https://example.com/1"}).json()["code"]
    other = client.post("/links", json={"url": "https://example.com/2"}).json()["code"]
    client.delete(f"/links/{code}")
    assert client.get(f"/links/{other}/stats").status_code == 200


def test_delete_unknown_code_returns_404(client):
    r = client.delete("/links/nope")
    assert r.status_code == 404
    assert r.json() == {"detail": "Nie ma takiego kodu"}


def test_delete_same_code_twice_returns_404_second_time(client):
    code = client.post("/links", json={"url": "https://example.com/1"}).json()["code"]
    assert client.delete(f"/links/{code}").status_code == 204
    r = client.delete(f"/links/{code}")
    assert r.status_code == 404
    assert r.json() == {"detail": "Nie ma takiego kodu"}
