import tkinter as tk
from types import SimpleNamespace

import pytest

from icu import event, main_panel


@pytest.fixture(scope="module")
def tk_root():
    root = tk.Tk()
    root.withdraw()
    try:
        yield root
    finally:
        root.destroy()


@pytest.mark.parametrize("init_size", [(800, 700), (1000, 1000)])
@pytest.mark.parametrize("target_size", [(1920, 1080), (500, 1200)])
def test_main_panel_preserves_aspect_ratio_when_maximised(
    tk_root, init_size, target_size
):
    init_w_px, init_h_px = init_size
    target_w_px, target_h_px = target_size
    event.initialise_global_event_callback(None)
    panel = main_panel.MainPanel(tk_root, width=init_w_px, height=init_h_px)
    try:
        init_w, init_h = panel.size
        expected_ratio = (init_w_px - main_panel.OUTER_PADDING * 2) / (
            init_h_px - main_panel.OUTER_PADDING * 2
        )
        assert init_w / init_h == pytest.approx(expected_ratio)

        # Simulate maximising or resizing to a different aspect ratio.
        panel.resize(SimpleNamespace(width=target_w_px, height=target_h_px))
        max_w, max_h = panel.size
        assert max_w / max_h == pytest.approx(expected_ratio)
        assert max_w <= target_w_px - main_panel.OUTER_PADDING * 2 + 1e-6
        assert max_h <= target_h_px - main_panel.OUTER_PADDING * 2 + 1e-6

        pos_x, pos_y = panel.position
        assert pos_x == pytest.approx((target_w_px - max_w) / 2)
        assert pos_y == pytest.approx((target_h_px - max_h) / 2)

        # Restoring the initial window dimensions restores size and position.
        panel.resize(SimpleNamespace(width=init_w_px, height=init_h_px))
        restored_w, restored_h = panel.size
        assert restored_w == pytest.approx(init_w)
        assert restored_h == pytest.approx(init_h)
        assert panel.position == pytest.approx(
            (main_panel.OUTER_PADDING, main_panel.OUTER_PADDING)
        )
    finally:
        panel.destroy()
