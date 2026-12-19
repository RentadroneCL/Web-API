import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app import create_app
from app.http.controllers.api import PredictionController


@pytest.fixture
def app() -> FastAPI:
    """
    Provides an instance of our FastAPI app.
    The models are replaced by an empty dict, so the tests
    run without the .h5 weights or TensorFlow being loaded.
    Returns
    -------
    FastAPI
    """
    app = create_app()
    app.dependency_overrides[PredictionController.get_models] = lambda: {}

    return app


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    """
    Provides a test client to send requests to the app.
    Returns
    -------
    TestClient
    """
    return TestClient(app)


@pytest.fixture
def fake_inference(monkeypatch):
    """
    Replaces the model inference with one that detects
    a single soiling fault in every image.
    """

    def run_inference(collection, models):
        for item in collection:
            item["objects"] = [
                {
                    "class": "1",
                    "label": "Soiling Fault",
                    "score": "0.87",
                    "xmax": 120,
                    "xmin": 10,
                    "ymax": 220,
                    "ymin": 20,
                }
            ]

        return collection

    monkeypatch.setattr(PredictionController, "run_inference", run_inference)
