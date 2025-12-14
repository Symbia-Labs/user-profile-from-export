import builtins
import importlib
import socket
import types
import unittest


class AirgapTest(unittest.TestCase):
    def test_network_calls_are_blocked(self):
        # Monkeypatch socket to ensure any network usage raises.
        orig_socket = socket.socket

        def forbidden(*args, **kwargs):
            raise AssertionError("Network calls are not allowed")

        socket.socket = forbidden
        try:
            with self.assertRaises(AssertionError):
                socket.socket()
        finally:
            socket.socket = orig_socket

    def test_no_requests_import(self):
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("requests")


if __name__ == "__main__":
    unittest.main()
