"""Electrics: what the Jetson makes of a dart motor that is off for an electrical reason."""
import pytest

from grappstar.comms.dart import Dart, DartError, DartRefused


class WireDart(Dart):
    """A dart that runs a held key for a moment, then refuses it. Texts of kedge_logic.h."""

    def __init__(self, event):
        super().__init__("127.0.0.1")
        self.event, self.n, self.sent = event, 0, []

    def _get(self, path, timeout=None, retries=None):
        self.sent.append(path)
        if path.startswith("/key"):
            self.n += 1
            if self.n > 3:
                raise DartRefused("/key", "stalled: release the key first")
        if path == "/status":
            return '{"phase": "IDLE", "seq": "idle", "t_ms": 5000, "event": "%s"}' % self.event
        return "ok"


def test_hold_with_an_open_wire_is_not_a_reached_stop():
    """The dart locks the key with the same word for a motor at its stop and for one with an open wire. "done" for arms
    that never moved would send a dart with its arms out into the launcher."""
    d = WireDart("deploy draws no current: wire open or shorted")
    with pytest.raises(DartError, match="draws no current"):
        d.hold("!", 2.0, period=0.01)
    assert d.sent[-1] == "/stop?disarm=0"


def test_hold_that_reaches_its_stop_still_ends_well():
    d = WireDart("stalled: deploy at 180 mA, stopped")
    d.hold("!", 2.0, period=0.01)
    assert d.sent[-1] == "/stop?disarm=0"
