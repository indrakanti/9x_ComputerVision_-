"""Shared supervised Tello UDP host. No command retry; no flight state inference."""
import json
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
        self.state_rejected = False
        self._command_faults = {}
        self.takeoff_sent = self.land_sent = False
        try:
            self.state_socket.bind(("0.0.0.0", state_port))
            self.state_socket.setblocking(False)
            self.rc_socket.connect(self.endpoint)
            self.rc_socket.setblocking(False)
        except OSError:
            self.close()
            raise

    @property
    def command_faults(self):
        """Latched per-command error reasons; a later successful ACK cannot clear them."""
        return dict(self._command_faults)

    @property
    def fault(self):
        return bool(self._command_faults)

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
            sock = None
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock.connect(self.endpoint)
                sock.setblocking(False)
                sock.send(command.encode("ascii"))
                self.pending.append((command, sock, monotonic()+5))
            except OSError:
                if sock is not None:
                    sock.close()
                self._command_faults[command] = "send_error"
                raise
        elif command.startswith("rc "):
            parts = command.split()
            if len(parts) != 5 or any(not -20 <= int(v) <= 20 for v in parts[1:]):
                raise ValueError("Invalid RC command")
            if not self.takeoff_sent or self.land_sent:
                raise RuntimeError("RC outside requested flight")
            try:
                self.rc_socket.send(command.encode("ascii"))
            except OSError:
                self._command_faults["rc"] = "send_error"
                raise
        else:
            raise ValueError("Unknown command")

    def poll(self):
        # Bounded drain; discard heavily backlogged samples rather than refreshing them.
        latest = None
        received = False
        self.state_rejected = False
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
            self.state_rejected = True
        if latest is not None:
            self.battery, self.state_packet = latest
            self.state_at = monotonic()
        for command, sock, deadline in self.pending[:]:
            # No receive timestamp is available: fail closed at the observation deadline,
            # even if a response has been queued in the socket.
            reason = "ack_timeout"
            if monotonic() < deadline:
                try:
                    reply = sock.recv(256).strip()
                except BlockingIOError:
                    continue
                except OSError:
                    reason = "receive_error"
                else:
                    if monotonic() < deadline:
                        reason = None if reply == b"ok" else "ack_rejected"
            if reason is not None:
                self._command_faults[command] = reason
            sock.close()
            self.pending.remove((command, sock, deadline))

    def close(self):
        for command, sock, _ in self.pending:
            sock.close()
            # Closing an unresolved command does not imply a successful response.
            self._command_faults.setdefault(command, "ack_unobserved")
        self.pending.clear()
        self.state_socket.close()
        self.rc_socket.close()


def report_command_faults(io, reported, log=None):
    """Report each latched fault once; qualification traces must record it."""
    for command, reason in io.command_faults.items():
        if command in reported:
            continue
        print(f"Transport fault: {command}: {reason}; verify aircraft independently", flush=True)
        if log is not None:
            log.write(json.dumps({"at": monotonic(), "transport_fault": command,
                                  "reason": reason})+"\n")
        reported.add(command)
