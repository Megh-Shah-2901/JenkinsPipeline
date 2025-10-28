import os
import sys
import pytest

# Ensure the db_app package directory is on sys.path so 'from app import app' works
HERE = os.path.dirname(__file__)
DBAPP_ROOT = os.path.abspath(os.path.join(HERE, '..'))
if DBAPP_ROOT not in sys.path:
    sys.path.insert(0, DBAPP_ROOT)

from app import app as db_app, db


@pytest.fixture
def client(tmp_path, monkeypatch):
    # Use a temporary sqlite file for tests
    db_file = tmp_path / "test.db"
    db_uri = f"sqlite:///{db_file}"
    db_app.config['SQLALCHEMY_DATABASE_URI'] = db_uri
    db_app.config['TESTING'] = True
    with db_app.app_context():
        db.create_all()
    with db_app.test_client() as c:
        yield c


def test_add_and_view_record(client):
    payload = {
        "sepal_length": 5.1,
        "sepal_width": 3.5,
        "petal_length": 1.4,
        "petal_width": 0.2,
        "predicted_class": 0
    }
    r = client.post('/add_record', json=payload)
    assert r.status_code == 201

    r2 = client.get('/view_records')
    data = r2.get_json()
    assert 'records' in data
    assert len(data['records']) == 1
    assert data['records'][0]['predicted_class'] == 0
