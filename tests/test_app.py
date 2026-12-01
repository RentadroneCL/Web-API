from app import __version__


def test_version():
    assert __version__ == "0.1.0"


def test_openapi_documentation_is_generated(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/prediction" in response.json()["paths"]


def test_interactive_documentation_is_served(client):
    response = client.get("/docs")

    assert response.status_code == 200


def test_prediction_returns_detected_objects(client, fake_inference):
    payload = [{"id": 3, "url": "https://example.com/solar-panel.jpg"}]

    response = client.post("/prediction", json=payload)

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": 3,
            "url": "https://example.com/solar-panel.jpg",
            "objects": [
                {
                    "class": "1",
                    "label": "Soiling Fault",
                    "score": "0.87",
                    "xmin": 10,
                    "xmax": 120,
                    "ymin": 20,
                    "ymax": 220,
                }
            ],
        }
    ]


def test_prediction_accepts_several_images(client, fake_inference):
    payload = [{"url": "a.jpg"}, {"url": "b.jpg"}]

    response = client.post("/prediction", json=payload)

    assert response.status_code == 200
    assert [item["url"] for item in response.json()] == ["a.jpg", "b.jpg"]


def test_prediction_requires_an_url(client):
    response = client.post("/prediction", json=[{"id": 3}])

    assert response.status_code == 422


def test_prediction_requires_a_list(client):
    response = client.post("/prediction", json={"url": "a.jpg"})

    assert response.status_code == 422


def test_prediction_requires_a_json_body(client):
    response = client.post("/prediction", content="not json")

    assert response.status_code == 422


def test_get_is_not_allowed(client):
    response = client.get("/prediction")

    assert response.status_code == 405
