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


def test_http_response():
    import json
    from http.server import ThreadingHTTPServer
    from threading import Thread
    from urllib.request import urlopen

    from app.server import Handler

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        worker = Thread(target=server.handle_request, daemon=True)
        worker.start()
        with urlopen(
            f"http://127.0.0.1:{server.server_port}/duration?seconds=3661", timeout=5
        ) as response:
            assert response.headers.get_content_type() == "application/json"
            assert json.load(response)["timecode"] == "01:01:01"
        worker.join(timeout=5)
