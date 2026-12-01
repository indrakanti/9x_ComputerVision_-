#pragma once
#include "dronevision/flight.hpp"
#include <memory>

namespace dronevision {
// Transport is injectable: tests never require an aircraft.
class CommandTransport {
public:
    virtual ~CommandTransport() = default;
    virtual std::string exchange(const std::string& command) = 0;
};

std::unique_ptr<CommandTransport> udp_transport(
    const std::string& host = "192.168.10.1", unsigned short port = 8889,
    int timeout_ms = 7000);

class TelloDrone final : public Drone {
public:
    explicit TelloDrone(std::unique_ptr<CommandTransport> transport);
    void connect() override;
    int get_battery() override;
    void takeoff() override;
    void move_forward(int distance) override;
    void land() override;
    void end() override;
    void stream_on();
    void stream_off();
private:
    void expect_ok(const std::string& command);
    void require_connected() const;
    std::unique_ptr<CommandTransport> transport_;
    bool connected_ = false;
    bool flight_uncertain_ = false;
    bool streaming_ = false;
};
}
