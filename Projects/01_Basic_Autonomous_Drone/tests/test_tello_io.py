import json
import socket
from io import StringIO
from time import monotonic, sleep
from unittest import TestCase
from unittest.mock import patch

from dronevision.tello_io import TelloIO, battery_from_state, report_command_faults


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
                last_at = io.state_at
                server.sendto(b"bat:invalid;", ("127.0.0.1", io.state_socket.getsockname()[1]))
                until = monotonic()+1
                while not io.state_rejected and monotonic() < until:
                    io.poll()
                    sleep(.01)
                self.assertTrue(io.state_rejected)
                self.assertIsNone(io.state_packet)
                self.assertEqual(io.state_at, last_at)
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
                self.assertEqual(io.command_faults, {"land": "ack_rejected"})
                with self.assertRaises(RuntimeError):
                    io.emit("land")
                with self.assertRaises(RuntimeError):
                    io.emit("rc 0 0 0 0")
            finally:
                io.close()


    def test_command_specific_faults_and_no_retry(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
            server.bind(("127.0.0.1", 0))
            server.settimeout(1)
            io = TelloIO("127.0.0.1", server.getsockname()[1], 0)
            try:
                with patch("dronevision.tello_io.monotonic", return_value=10):
                    io.emit("takeoff")
                    _, takeoff_peer = server.recvfrom(256)
                with patch("dronevision.tello_io.monotonic", return_value=11):
                    io.emit("land")
                    _, land_peer = server.recvfrom(256)
                    self.assertNotEqual(takeoff_peer, land_peer)
                    server.sendto(b"ok", land_peer)
                    until = monotonic()+1
                    while len(io.pending) == 2 and monotonic() < until:
                        io.poll()
                        sleep(.01)
                    self.assertEqual(len(io.pending), 1)
                # No reply to takeoff: expire only that command, not LAND.
                with patch("dronevision.tello_io.monotonic", return_value=15):
                    io.poll()
                self.assertEqual(io.command_faults, {"takeoff": "ack_timeout"})
                self.assertTrue(io.fault)
                self.assertFalse(io.pending)
                output = StringIO()
                reported = set()
                report_command_faults(io, reported, output)
                report_command_faults(io, reported, output)
                records = [json.loads(line) for line in output.getvalue().splitlines()]
                self.assertEqual(len(records), 1)
                self.assertEqual(records[0]["transport_fault"], "takeoff")
                self.assertEqual(records[0]["reason"], "ack_timeout")
                with self.assertRaises(RuntimeError):
                    io.emit("land")
                with self.assertRaises(RuntimeError):
                    io.emit("takeoff")
            finally:
                io.close()

    def test_ack_at_deadline_is_not_accepted(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
            server.bind(("127.0.0.1", 0))
            server.settimeout(1)
            io = TelloIO("127.0.0.1", server.getsockname()[1], 0)
            try:
                with patch("dronevision.tello_io.monotonic", return_value=10):
                    io.emit("land")
                    _, peer = server.recvfrom(256)
                    server.sendto(b"ok", peer)
                with patch("dronevision.tello_io.monotonic", return_value=15):
                    io.poll()
                self.assertEqual(io.command_faults, {"land": "ack_timeout"})
            finally:
                io.close()

    def test_unobserved_ack_on_close_is_not_success(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
            server.bind(("127.0.0.1", 0))
            io = TelloIO("127.0.0.1", server.getsockname()[1], 0)
            try:
                io.emit("takeoff")
            finally:
                io.close()
            self.assertTrue(io.fault)
            self.assertEqual(io.command_faults, {"takeoff": "ack_unobserved"})

    def test_send_failure_is_command_specific_and_not_retried(self):
        io = TelloIO("127.0.0.1", 8889, 0)
        try:
            with patch("dronevision.tello_io.socket.socket", side_effect=OSError("test")):
                with self.assertRaises(OSError):
                    io.emit("takeoff")
                with self.assertRaises(RuntimeError):
                    io.emit("takeoff")
                with self.assertRaises(OSError):
                    io.emit("land")
                with self.assertRaises(RuntimeError):
                    io.emit("land")
            self.assertEqual(io.command_faults, {"takeoff": "send_error", "land": "send_error"})
            self.assertTrue(io.fault)
        finally:
            io.close()
