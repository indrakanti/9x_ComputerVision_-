// Local UDP loopback only: no physical drone commands.
#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
using Socket = SOCKET;
using Length = int;
constexpr Socket invalid_socket = INVALID_SOCKET;
void close_socket(Socket s) { closesocket(s); }
#else
#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
using Socket = int;
using Length = socklen_t;
constexpr Socket invalid_socket = -1;
void close_socket(Socket s) { close(s); }
#endif
#include <iostream>
#include <stdexcept>
#include <string>

struct Network {
    Network() {
#ifdef _WIN32
        WSADATA data{};
        if (WSAStartup(MAKEWORD(2, 2), &data) != 0)
            throw std::runtime_error("WSAStartup failed");
#endif
    }
    ~Network() {
#ifdef _WIN32
        WSACleanup();
#endif
    }
};
struct UdpSocket {
    Socket value = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    UdpSocket() {
        if (value == invalid_socket) throw std::runtime_error("socket failed");
#ifdef _WIN32
        DWORD timeout = 2000;
#else
        timeval timeout{2, 0};
#endif
        if (setsockopt(value, SOL_SOCKET, SO_RCVTIMEO,
                       reinterpret_cast<const char*>(&timeout), sizeof(timeout)) != 0) {
            close_socket(value);
            throw std::runtime_error("setsockopt failed");
        }
    }
    ~UdpSocket() { close_socket(value); }
    UdpSocket(const UdpSocket&) = delete;
    UdpSocket& operator=(const UdpSocket&) = delete;
};
int main() {
    try {
        Network network;
        UdpSocket server, client;
        sockaddr_in address{};
        address.sin_family = AF_INET;
        address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
        if (bind(server.value, reinterpret_cast<sockaddr*>(&address), sizeof(address)) != 0)
            throw std::runtime_error("bind failed");
        Length size = sizeof(address);
        if (getsockname(server.value, reinterpret_cast<sockaddr*>(&address), &size) != 0)
            throw std::runtime_error("getsockname failed");
        if (sendto(client.value, "command", 7, 0,
                   reinterpret_cast<sockaddr*>(&address), size) != 7)
            throw std::runtime_error("send failed");
        char buffer[32]{};
        sockaddr_in peer{};
        size = sizeof(peer);
        const auto n = recvfrom(server.value, buffer, sizeof(buffer), 0,
                                reinterpret_cast<sockaddr*>(&peer), &size);
        if (n != 7 || std::string(buffer, 7) != "command")
            throw std::runtime_error("Unexpected command");
        if (sendto(server.value, "ok", 2, 0, reinterpret_cast<sockaddr*>(&peer), size) != 2)
            throw std::runtime_error("reply failed");
        const auto reply = recvfrom(client.value, buffer, sizeof(buffer), 0, nullptr, nullptr);
        if (reply != 2 || std::string(buffer, 2) != "ok")
            throw std::runtime_error("Unexpected reply");
        std::cout << "command -> ok\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
