import pytest

from notesapp import app as notes


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(notes, "DB_PATH", str(tmp_path / "test.db"))
    notes.init_db()
    return notes.app.test_client()


def test_hello(client):
    assert client.get("/hello?name=Sam").data == b"<h1>Hello Sam</h1>"


def test_search_finds_matching_notes(client):
    assert client.get("/search?q=bank").get_json() == {"results": ["Call the bank"]}


def test_search_no_match(client):
    assert client.get("/search?q=zzz").get_json() == {"results": []}


def test_hello_escapes_html(client):
    body = client.get("/hello?name=<script>alert(1)</script>").data
    assert b"<script>" not in body
    assert b"&lt;script&gt;" in body


def test_search_is_not_injectable(client):
    assert client.get("/search?q=' OR '1'='1").get_json() == {"results": []}


@pytest.mark.parametrize("host", ["127.0.0.1; ls", "example.com", "$(whoami)", ""])
def test_ping_rejects_non_ip_hosts(client, host):
    response = client.get("/ping", query_string={"host": host})
    assert response.status_code == 400
