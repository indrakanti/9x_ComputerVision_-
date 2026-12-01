#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
using Socket = SOCKET;
constexpr Socket bad_socket = INVALID_SOCKET;
static void close_socket(Socket s) { closesocket(s); }
#else
#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
using Socket = int;
constexpr Socket bad_socket = -1;
static void close_socket(Socket s) { close(s); }
#endif
#include "dronevision/tello.hpp"
#include <stdexcept>

namespace dronevision {
namespace {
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
struct SocketGuard {
    Socket fd = socket(AF_INET, SOCK_DGRAM, IPPROTO_UDP);
    SocketGuard() {
        if (fd == bad_socket) throw std::runtime_error("Socket failed");
    }
    ~SocketGuard() { close_socket(fd); }
    SocketGuard(const SocketGuard&) = delete;
    SocketGuard& operator=(const SocketGuard&) = delete;
};
class UdpTransport final : public CommandTransport {
public:
    UdpTransport(const std::string& host, unsigned short port, int timeout)
        : timeout_(timeout) {
        if (timeout < 1 || port == 0) throw std::invalid_argument("Invalid endpoint");
        address_.sin_family = AF_INET;
        address_.sin_port = htons(port);
        if (inet_pton(AF_INET, host.c_str(), &address_.sin_addr) != 1)
            throw std::invalid_argument("Expected IPv4 address");
    }
    std::string exchange(const std::string& command) override {
        if (command.empty() || command.size() > 128)
            throw std::invalid_argument("Invalid command length");
        // Fresh source port for each request: late replies to a previous
        // command cannot normally be mistaken for the next response.
        SocketGuard sock;
#ifdef _WIN32
        DWORD wait = static_cast<DWORD>(timeout_);
#else
        timeval wait{timeout_ / 1000, (timeout_ % 1000) * 1000};
#endif
        if (setsockopt(sock.fd, SOL_SOCKET, SO_RCVTIMEO,
                       reinterpret_cast<const char*>(&wait),
                       static_cast<int>(sizeof(wait))) != 0)
            throw std::runtime_error("Timeout setup failed");
        if (::connect(sock.fd, reinterpret_cast<sockaddr*>(&address_),
                      static_cast<int>(sizeof(address_))) != 0)
            throw std::runtime_error("UDP connect failed");
        const int count = static_cast<int>(command.size());
        if (send(sock.fd, command.data(), count, 0) != count)
            throw std::runtime_error("Command send failed");
        char buffer[256]{};
        const auto n = recv(sock.fd, buffer, static_cast<int>(sizeof(buffer)), 0);
        if (n <= 0 || n >= static_cast<decltype(n)>(sizeof(buffer)))
            throw std::runtime_error("Missing or oversized Tello response");
        std::string reply(buffer, static_cast<std::size_t>(n));
        const auto last = reply.find_last_not_of(" \r\n\t");
        if (last == std::string::npos) throw std::runtime_error("Empty response");
        reply.resize(last + 1);
        return reply;
    }
private:
    Network network_;
    sockaddr_in address_{};
    int timeout_;
};
}
std::unique_ptr<CommandTransport> udp_transport(
    const std::string& host, unsigned short port, int timeout_ms) {
    return std::make_unique<UdpTransport>(host, port, timeout_ms);
}
}
