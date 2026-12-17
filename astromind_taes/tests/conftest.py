"""Every benchmark test executes with outgoing networking disabled."""
import os
import socket
from pathlib import Path

import pytest


def pytest_configure(config):
    # Plain pytest, including tmp_path-based tests, must respect the package-only
    # write boundary. Explicit --basetemp remains available for independent runs.
    if config.option.basetemp is None:
        parent = Path(__file__).resolve().parents[1] / ".tmp"
        parent.mkdir(exist_ok=True)
        config.option.basetemp = str(parent / f"pytest_{os.getpid()}")


@pytest.fixture(scope="session", autouse=True)
def forbid_network():
    """Block TCP, UDP and name resolution, including libraries' socket routes."""
    def blocked(*args, **kwargs):
        raise AssertionError("AstroMind-TAES tests are offline: socket networking is forbidden")

    with pytest.MonkeyPatch.context() as patch:
        for method in ("connect", "connect_ex", "sendto", "sendall", "send"):
            patch.setattr(socket.socket, method, blocked)
        for function in ("create_connection", "getaddrinfo", "gethostbyname", "gethostbyname_ex", "gethostbyaddr"):
            patch.setattr(socket, function, blocked)
        yield
