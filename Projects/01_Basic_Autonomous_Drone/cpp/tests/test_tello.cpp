#include "dronevision/tello.hpp"
#include <deque>
#include <iostream>
#include <stdexcept>

using namespace dronevision;
class Scripted final : public CommandTransport {
public:
    std::deque<std::string> replies;
    std::vector<std::string> sent;
    std::string exchange(const std::string& command) override {
        sent.push_back(command);
        if (replies.empty()) throw std::runtime_error("No response");
        auto reply = replies.front();
        replies.pop_front();
        return reply;
    }
};
void require(bool value) {
    if (!value) throw std::runtime_error("Check failed");
}
int main() {
    try {
        auto script = std::make_unique<Scripted>();
        auto* s = script.get();
        s->replies = {"ok", "80", "80", "ok", "ok", "ok"};
        TelloDrone drone(std::move(script));
        first_flight(drone, 20);
        require(s->sent == std::vector<std::string>{
            "command", "battery?", "battery?", "takeoff", "forward 20", "land"});
        auto failed = std::make_unique<Scripted>();
        auto* f = failed.get();
        f->replies = {"ok", "80", "80", "error", "ok"};
        TelloDrone uncertain(std::move(failed));
        bool rejected = false;
        try { first_flight(uncertain, 20); }
        catch (const std::runtime_error&) { rejected = true; }
        require(rejected && f->sent.back() == "land");
        auto video = std::make_unique<Scripted>();
        auto* v = video.get();
        v->replies = {"ok", "ok", "ok"};
        TelloDrone grounded(std::move(video));
        grounded.connect();
        grounded.stream_on();
        grounded.end();
        require(v->sent == std::vector<std::string>{"command", "streamon", "streamoff"});
        auto bad = std::make_unique<Scripted>();
        auto* q = bad.get();
        q->replies = {"ok", "101"};
        TelloDrone malformed(std::move(bad));
        malformed.connect();
        rejected = false;
        try { malformed.get_battery(); }
        catch (const std::runtime_error&) { rejected = true; }
        require(rejected);
        malformed.end();
        std::cout << "Tello protocol checks passed\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
