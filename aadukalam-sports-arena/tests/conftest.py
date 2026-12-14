import pytest
import app as application

@pytest.fixture
def client(tmp_path, monkeypatch):
    db = tmp_path / "test.db"
    monkeypatch.setattr(application, "DATABASE_PATH", str(db))
    application.init_db()
    application.app.config.update(TESTING=True, SECRET_KEY="test-secret")
    with application.app.test_client() as c:
        yield c

