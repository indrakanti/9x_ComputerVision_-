"""Exercise the actual native socket transport on local loopback."""
import socket
import subprocess
import sys
import threading


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        server.bind(("127.0.0.1", 0))
        server.settimeout(3)
        port = server.getsockname()[1]
        seen = []

        def respond() -> None:
            message, peer = server.recvfrom(256)
            seen.append(message)
            server.sendto(b"ok\r\n", peer)

        worker = threading.Thread(target=respond)
        worker.start()
        try:
            subprocess.run([sys.argv[1], str(port)], check=True, timeout=5)
        finally:
            worker.join()
        if seen != [b"command"]:
            raise RuntimeError("Unexpected datagram")
    print("Native socket integration passed")


if __name__ == "__main__":
    main()
