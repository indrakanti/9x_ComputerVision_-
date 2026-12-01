import socket


def main() -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
            server.bind(("127.0.0.1", 0))
            server.settimeout(2)
            client.settimeout(2)
            client.sendto(b"command", server.getsockname())
            message, address = server.recvfrom(1024)
            server.sendto(b"ok", address)
            reply, _ = client.recvfrom(1024)
            print(f"{message.decode()} -> {reply.decode()}")


if __name__ == "__main__":
    main()
