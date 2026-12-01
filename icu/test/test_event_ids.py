import time

from icu import event


class _RecordingLogger:
    def __init__(self):
        self.events = []

    def log(self, ev):
        self.events.append(ev)

    def close(self):
        pass


class _RecordingSink:
    def __init__(self):
        self.events = []

    def sink(self, ev):
        self.events.append(ev)


class _ImmediateScheduler:
    def __init__(self):
        self.callbacks = []

    def after(self, sleep, fn, *args):
        self.callbacks.append((sleep, fn, args))

    def step(self):
        callbacks = self.callbacks
        self.callbacks = []
        for _, fn, args in callbacks:
            fn(*args)

    def close(self):
        pass


def test_external_event_receives_unique_icu_event_id(monkeypatch):
    logger = _RecordingLogger()
    sink_a = _RecordingSink()
    sink_b = _RecordingSink()

    monkeypatch.setattr(event, "EVENT_NAME", 0)
    scheduler = _ImmediateScheduler()
    monkeypatch.setattr(event, "event_scheduler", scheduler)

    event.initialise_global_event_callback(logger)
    event.GLOBAL_EVENT_CALLBACK.register_sink("Highlight:FuelMonitor", sink_a)
    event.GLOBAL_EVENT_CALLBACK.register_sink("Highlight:SystemMonitor", sink_b)

    # Simulate prior internal ICU events (IDs "1", "2", "3").
    internal_events = [
        event.Event("EyeTracker:0", "Overlay:0", label="gaze", x=10, y=20)
        for _ in range(3)
    ]
    for ev in internal_events:
        event.GLOBAL_EVENT_CALLBACK.trigger(ev)

    # Simulate an external agent process whose own EVENT_NAME counter started at 0,
    # producing colliding IDs "1" and "2".
    ext_source = event.ExternalEventSource()
    event.add_event_source(ext_source)

    agent_ev_1 = event.Event(
        "agent-1", "Highlight:FuelMonitor", label="highlight", value=False
    )
    agent_ev_1.name = "1"
    agent_ev_2 = event.Event(
        "agent-1",
        ("Highlight:FuelMonitor", "Highlight:SystemMonitor"),
        label="highlight",
        value=True,
    )
    agent_ev_2.name = "2"

    ext_source._ExternalEventSource__buffer.put(agent_ev_1)
    ext_source._ExternalEventSource__buffer.put(agent_ev_2)
    deadline = time.monotonic() + 1.0
    while ext_source.empty() and time.monotonic() < deadline:
        time.sleep(0.005)

    event.GLOBAL_EVENT_CALLBACK.schedule_external(sleep=50)
    scheduler.step()

    assert len(sink_a.events) == 2
    assert len(sink_b.events) == 1

    all_logged_ids = [ev.name for ev in logger.events]
    assert len(all_logged_ids) == 6
    assert len(set(all_logged_ids)) == len(all_logged_ids), (
        f"Duplicate event IDs found: {all_logged_ids}"
    )

    event.close()
