import os
import sys
import pickle
import numpy as np
import pytest

# Ensure the web_app package directory is on sys.path so 'from app import app' works
HERE = os.path.dirname(__file__)
WEBAPP_ROOT = os.path.abspath(os.path.join(HERE, '..'))
if WEBAPP_ROOT not in sys.path:
    sys.path.insert(0, WEBAPP_ROOT)

from app import app as flask_app


@pytest.fixture
def client():
    flask_app.config['TESTING'] = True
    with flask_app.test_client() as c:
        yield c


def test_home_page(client):
    r = client.get('/')
    assert r.status_code == 200
    assert b'<form' in r.data or b'Predicted class' in r.data


def test_model_load_and_predict():
    # Ensure model.pkl exists relative to web_app folder
    here = os.path.dirname(__file__)
    model_path = os.path.abspath(os.path.join(here, '..', 'model.pkl'))
    assert os.path.exists(model_path), f"model.pkl not found at {model_path}"
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    sample = np.array([[5.1, 3.5, 1.4, 0.2]])
    pred = model.predict(sample)
    assert hasattr(pred, '__len__')


def test_predict_route_posts_db(monkeypatch, client):
    # Mock requests.post inside the app so the DB service is not required
    called = {}

    def fake_post(url, json=None, **kwargs):
        called['url'] = url
        class Dummy:
            status_code = 201
            def json(self):
                return {"message": "ok"}
        return Dummy()

    # monkeypatch the requests.post used in app.py
    monkeypatch.setattr('app.requests.post', fake_post)

    data = {
        'sepal_length': '5.1',
        'sepal_width': '3.5',
        'petal_length': '1.4',
        'petal_width': '0.2'
    }
    r = client.post('/predict', data=data, follow_redirects=True)
    assert r.status_code == 200
    assert b'Predicted class' in r.data
    assert 'add_record' in called['url']
