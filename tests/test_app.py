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
