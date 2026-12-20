import pytest

from app.server import respond


@pytest.mark.parametrize(
    "seconds,expected",
    [(0, "00:00:00"), (60, "00:01:00"), (3661, "01:01:01"), (999999, "277:46:39")],
)
def test_timecode(seconds, expected):
    assert respond(f"/duration?seconds={seconds}") == (
        200,
        {"seconds": seconds, "timecode": expected},
    )


@pytest.mark.parametrize("value", ["", "-3", "2.5", "1000000", "1&seconds=2", "²"])
def test_bad_input(value):
    assert respond(f"/duration?seconds={value}")[0] == 400


def test_routes(monkeypatch):
    monkeypatch.setenv("APP_VERSION", "demo")
    assert respond("/health") == (200, {"status": "ok", "version": "demo"})
    assert respond("/missing")[0] == 404
