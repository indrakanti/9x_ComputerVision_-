# Lab 03 — Wi-Fi and UDP
Connect the laptop to the Tello Wi-Fi network for hardware labs.
Tello SDK uses UDP: command port 8889, telemetry port 8890, video port 11111.
UDP has no delivery guarantee. The SDK library manages command responses.
Practice with a local UDP echo on your own computer, no drone needed:
```sh
python lessons/03_udp/example.py
```
Expected: command -> ok. Exercise: change the message to battery?.
The mock echo is not a Tello SDK emulator; it replies ok to any message.
Reference: https://djitellopy.readthedocs.io/en/latest/tello/

## C++ track
Build from the project root using the README commands, then run the `drone_udp` executable. Source: [udp.cpp](../../cpp/examples/udp.cpp). Expected output is identical to Python. Exercise: change both the sent and expected message to `battery?`, updating its byte count. The local echo still returns `ok`.
