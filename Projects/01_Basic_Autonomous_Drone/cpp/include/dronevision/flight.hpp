#pragma once
#include <string>
#include <vector>

namespace dronevision {
double target_percentage(int target, int total);

class Drone {
public:
    virtual ~Drone() = default;
    virtual void connect() = 0;
    virtual int get_battery() = 0;
    virtual void takeoff() = 0;
    virtual void move_forward(int distance) = 0;
    virtual void land() = 0;
    virtual void end() = 0;
};

class MockDrone : public Drone {
public:
    explicit MockDrone(int battery = 80) : battery_(battery) {}
    void connect() override;
    int get_battery() override;
    void takeoff() override;
    void move_forward(int distance) override;
    void land() override;
    void end() override;
    const std::vector<std::string>& commands() const { return commands_; }
    bool airborne() const { return airborne_; }
    bool connected() const { return connected_; }
private:
    int battery_;
    bool connected_ = false;
    bool airborne_ = false;
    std::vector<std::string> commands_;
};

void first_flight(Drone& drone, int distance = 50);
}
