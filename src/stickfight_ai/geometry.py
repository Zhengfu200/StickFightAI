from __future__ import annotations


def client_rect_to_screen(left: int, top: int, right: int, bottom: int, origin_x: int, origin_y: int) -> tuple[int, int, int, int]:
    """Translate a Win32 client rectangle into an absolute desktop rectangle."""
    return left + origin_x, top + origin_y, right + origin_x, bottom + origin_y


def valid_yolo_label(label: list[float]) -> bool:
    """Validate [class, center_x, center_y, width, height] YOLO normalized label."""
    if len(label) != 5 or int(label[0]) != label[0] or not 0 <= label[0] <= 3:
        return False
    _, cx, cy, width, height = label
    return 0 < width <= 1 and 0 < height <= 1 and 0 <= cx <= 1 and 0 <= cy <= 1 and cx - width / 2 >= 0 and cy - height / 2 >= 0 and cx + width / 2 <= 1 and cy + height / 2 <= 1

