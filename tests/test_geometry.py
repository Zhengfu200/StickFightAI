from stickfight_ai.geometry import client_rect_to_screen, valid_yolo_label


def test_client_rect_to_screen() -> None:
    assert client_rect_to_screen(0, 0, 1920, 1080, 100, 50) == (100, 50, 2020, 1130)


def test_valid_yolo_label_accepts_bounds() -> None:
    assert valid_yolo_label([0, 0.5, 0.5, 1.0, 1.0])
    assert valid_yolo_label([3, 0.25, 0.75, 0.1, 0.2])


def test_valid_yolo_label_rejects_out_of_bounds() -> None:
    assert not valid_yolo_label([4, 0.5, 0.5, 0.1, 0.1])
    assert not valid_yolo_label([0, 0.01, 0.5, 0.1, 0.1])

