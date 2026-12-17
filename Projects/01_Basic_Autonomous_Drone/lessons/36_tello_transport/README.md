# Lab 36 — Shared Tello command transport

Read `src/dronevision/tello_io.py` and `tests/test_tello_io.py`.
Run `python -m unittest discover -s tests -p test_tello_io.py` on loopback only.
Exercise: reject a duplicated LAND request and inject an invalid battery packet.
Explain why a reply to a command and a new ground observation are distinct.
The same host serves both Python and C++ engines.
