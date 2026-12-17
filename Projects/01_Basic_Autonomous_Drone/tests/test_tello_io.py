import socket
from time import monotonic, sleep
from unittest import TestCase

from dronevision.tello_io import TelloIO, battery_from_state


class TestTelloIO(TestCase):
    def test_parser(self):
        self.assertEqual(battery_from_state(b"h:0;bat:80;tof:10;\r\n"), 80)
        for invalid in (b"bat:101;", b"bat:-1;", b"h:2;", b"bat:1;bat:2;", b"bat:foo;"):
            with self.assertRaises(ValueError):
                battery_from_state(invalid)

    def test_loopback(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
            server.bind(("127.0.0.1", 0))
            server.settimeout(1)
            io = TelloIO("127.0.0.1", server.getsockname()[1], 0)
            try:
                server.sendto(b"bat:74;h:0;", ("127.0.0.1", io.state_socket.getsockname()[1]))
                until = monotonic()+1
                while io.battery < 0 and monotonic() < until:
                    io.poll()
                    sleep(.01)
                self.assertEqual(io.battery, 74)
                io.emit("takeoff")
                packet, peer = server.recvfrom(256)
                self.assertEqual(packet, b"takeoff")
                server.sendto(b"ok", peer)
                with self.assertRaises(RuntimeError):
                    io.emit("takeoff")
                io.emit("rc 0 10 0 0")
                self.assertEqual(server.recvfrom(256)[0], b"rc 0 10 0 0")
                with self.assertRaises(ValueError):
                    io.emit("rc 0 21 0 0")
                io.emit("land")
                packet, peer = server.recvfrom(256)
                self.assertEqual(packet, b"land")
                server.sendto(b"error", peer)
                until = monotonic()+1
                while not io.fault and monotonic() < until:
                    io.poll()
                    sleep(.01)
                self.assertTrue(io.fault)
                with self.assertRaises(RuntimeError):
                    io.emit("land")
                with self.assertRaises(RuntimeError):
                    io.emit("rc 0 0 0 0")
            finally:
                io.close()
