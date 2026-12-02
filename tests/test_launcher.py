"""A conflicting service is preserved; Quantaris reserves a different loopback port."""

import socket

import pytest

from quantaris.__main__ import bind_local
from quantaris.config import Settings


def test_port_conflict_uses_another_reserved_loopback_socket():
    with socket.socket() as other:
        other.bind(("127.0.0.1", 0))
        other.listen(1)
        port = other.getsockname()[1]
        if port > 65515:
            pytest.skip("ephemeral port outside tested fallback range")
        settings, reserved = bind_local(Settings(port=port))
        try:
            assert port < settings.port <= port + 20
            assert reserved.getsockname() == ("127.0.0.1", settings.port)
            assert other.getsockname()[1] == port
        finally:
            reserved.close()


def test_strict_port_refuses_without_stopping_existing_service():
    with socket.socket() as other:
        other.bind(("127.0.0.1", 0))
        other.listen(1)
        with pytest.raises(OSError, match="occupied"):
            bind_local(Settings(port=other.getsockname()[1]), strict_port=True)
