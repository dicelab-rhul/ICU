import tkinter as tk

import pytest

from icu import component, event, tracking
from icu.config import default


@pytest.fixture(scope="module")
def tk_root():
    root = tk.Tk()
    root.withdraw()
    try:
        yield root
    finally:
        root.destroy()


def test_canvas_widget_debug_tracks_move_and_resize(tk_root):
    canvas = tk.Canvas(tk_root, width=500, height=500)
    try:
        parent = component.CanvasWidget(canvas, x=0, y=0, width=400, height=400)
        child = component.CanvasWidget(canvas, x=0, y=0, width=100, height=100)
        parent.components["child"] = child

        # Enable debug before layout changes position and size.
        child.debug()

        parent.layout_manager.fill("child", "Y")
        parent.layout_manager.split("child", "X", 0.5)
        parent.position = (20, 30)
        parent.size = (200, 300)

        debug_rect = child._CanvasWidget__debug
        assert canvas.coords(debug_rect.component) == pytest.approx(
            [child.x, child.y, child.x + child.width, child.y + child.height]
        )

        # Calling debug() again reuses the existing debug rectangle.
        item_count = len(canvas.find_all())
        child.debug()
        assert len(canvas.find_all()) == item_count
    finally:
        canvas.destroy()


def test_tracking_debug_matches_square_background_bounds(tk_root, monkeypatch):
    monkeypatch.setattr(tracking.Tracking, "__instance__", None)
    event.initialise_global_event_callback(None)
    canvas = tk.Canvas(tk_root, width=800, height=700)
    try:
        cfg = default.default_config()
        cfg["overlay"]["enable"] = False

        container = component.CanvasWidget(canvas, x=10, y=20, width=780, height=390)
        tw = tracking.Tracking(canvas, cfg, size=350)
        container.components["tracking"] = tw
        tw.debug()

        container.layout_manager.fill("tracking", "Y")
        container.layout_manager.split("tracking", "X", 350 / 800)

        bg = tw.components["background"]
        debug_rect = tw._CanvasWidget__debug
        assert canvas.coords(debug_rect.component) == pytest.approx(
            [bg.x, bg.y, bg.x + bg.width, bg.y + bg.height]
        )
    finally:
        canvas.destroy()
