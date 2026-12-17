"""Shared supervised Tello UDP host. No command retry; no flight state inference."""
import socket
from time import monotonic


def battery_from_state(packet: bytes) -> int:
    fields = packet.decode("ascii").strip().split(";")
    values = [field[4:] for field in fields if field.startswith("bat:")]
    if len(values) != 1 or not values[0].isascii() or not values[0].isdigit():
        raise ValueError("Invalid battery telemetry")
    battery = int(values[0])
    if not 0 <= battery <= 100:
        raise ValueError("Invalid battery range")
    return battery


class TelloIO:
    """Independent sockets for one-shot commands, RC and unsolicited state."""

    def __init__(self, host="192.168.10.1", port=8889, state_port=8890):
        self.endpoint = (host, port)
        self.host = host
        self.state_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.rc_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.pending = []
        self.battery = -1
        self.state_at = -1.0
        self.state_packet = None
        self.fault = False
        self.takeoff_sent = self.land_sent = False
        try:
            self.state_socket.bind(("0.0.0.0", state_port))
            self.state_socket.setblocking(False)
            self.rc_socket.connect(self.endpoint)
            self.rc_socket.setblocking(False)
        except OSError:
            self.close()
            raise

    def setup(self, command):
        if command not in ("command", "streamon", "streamoff"):
            raise ValueError("Not a setup command")
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(5)
            sock.connect(self.endpoint)
            sock.send(command.encode("ascii"))
            if sock.recv(256).strip() != b"ok":
                raise RuntimeError(f"Tello rejected {command}")

    def serial(self):
        """Read hardware identity before arming; unsupported devices fail closed."""
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(3)
            sock.connect(self.endpoint)
            sock.send(b"sn?")
            value = sock.recv(256).decode("ascii").strip()
            if not 6 <= len(value) <= 64 or not value.isalnum() or value.lower() == "error":
                raise RuntimeError("Unrecognized aircraft serial")
            return value

    def emit(self, command):
        if not command:
            return
        if command in ("takeoff", "land"):
            if command == "takeoff":
                if self.takeoff_sent or self.land_sent:
                    raise RuntimeError("Takeoff already attempted or landing requested")
                self.takeoff_sent = True
            else:
                if self.land_sent:
                    raise RuntimeError("Landing already attempted")
                self.land_sent = True
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            try:
                sock.connect(self.endpoint)
                sock.setblocking(False)
                sock.send(command.encode("ascii"))
                self.pending.append((sock, monotonic()+5))
            except OSError:
                sock.close()
                self.fault = True
                raise
        elif command.startswith("rc "):
            parts = command.split()
            if len(parts) != 5 or any(not -20 <= int(v) <= 20 for v in parts[1:]):
                raise ValueError("Invalid RC command")
            if not self.takeoff_sent or self.land_sent:
                raise RuntimeError("RC outside requested flight")
            self.rc_socket.send(command.encode("ascii"))
        else:
            raise ValueError("Unknown command")

    def poll(self):
        # Bounded drain; discard heavily backlogged samples rather than refreshing them.
        latest = None
        received = False
        for _ in range(64):
            try:
                packet, source = self.state_socket.recvfrom(2048)
            except BlockingIOError:
                break
            if source[0] == self.host:
                received = True
                try:
                    latest = (battery_from_state(packet), packet)
                except (ValueError, UnicodeError):
                    latest = None
        else:
            latest = None
            received = True
        if latest is None and received:
            self.state_packet = None
        if latest is not None:
            self.battery, self.state_packet = latest
            self.state_at = monotonic()
        for sock, deadline in self.pending[:]:
            try:
                reply = sock.recv(256).strip()
            except BlockingIOError:
                if monotonic() < deadline:
                    continue
                reply = b""
            except OSError:
                reply = b""
            if reply != b"ok":
                self.fault = True
            sock.close()
            self.pending.remove((sock, deadline))

    def close(self):
        for sock, _ in self.pending:
            sock.close()
        self.pending.clear()
        self.state_socket.close()
        self.rc_socket.close()
