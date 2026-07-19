from fastapi.testclient import TestClient

from stickfight_ai.api import create_api
from stickfight_ai.models import Detection, FrameResult, empty_result
from stickfight_ai.state import LatestResult


def test_detection_serializes_centers() -> None:
    target = Detection("blue", 9, 0.876, (10, 20, 30, 60))
    data = target.as_dict(100, 100)
    assert data["center_xy"] == [20.0, 40.0]
    assert data["center_norm"] == [0.2, 0.4]


def test_api_returns_empty_and_latest_frame() -> None:
    latest = LatestResult()
    app = TestClient(create_api(latest))
    assert app.get("/latest").json()["status"] == "waiting"
    latest.set(FrameResult(123, 1920, 1080, 4.5, (), "ok"))
    body = app.get("/latest").json()
    assert body["timestamp_ms"] == 123
    assert body["targets"] == []


def test_latest_result_replaces_old_track_ids() -> None:
    latest = LatestResult()
    latest.set(FrameResult(1, 10, 10, 1, (Detection("red", 1, .9, (0, 0, 5, 5)),)))
    latest.set(empty_result("window_missing"))
    assert latest.get().status == "window_missing"
    assert latest.get().detections == ()

