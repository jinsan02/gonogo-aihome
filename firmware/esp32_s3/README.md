# ESP32-S3 target placeholder

Planned first target: Matter-over-Wi-Fi On/Off endpoint with physical-button LOCAL input, LED output, and Source-aware Interaction Trace.

The first implementation question is whether the high-level ESP-Matter callback exposes Fabric context and authenticated CASE Peer Node ID; otherwise investigate an appropriate connectedhomeip lower-layer hook.
