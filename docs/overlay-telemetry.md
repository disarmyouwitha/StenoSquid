# Stroke telemetry, version 1

In the Javelin layer the left controller emits physical steno key transitions
accepted by its engine and the engine's completed paper-tape chord. The
controller timestamps transitions in uptime milliseconds. Right-half keys are
timestamped as they reach the left controller. Bluetooth split transit and
debounce precede that clock observation.

The telemetry client uses the existing vendor HID collection (usage page
0xFF31, usage 0x74), report ID 0, over USB or paired Bluetooth. Bluetooth
uses the Manager's encrypted HID connection to the active host profile. Each 63-byte report starts with 0xD3 and version
1. All multibyte fields are little-endian.

| Offset | Request | Response |
| --- | --- | --- |
| 0 | Magic | Magic |
| 1 | Version | Version |
| 2 | Poll (1), stop (2) | Event count, 0–4 |
| 3–6 | Nonzero stream identifier | Echoed identifier |
| 7–10 | Reserved | Next sequence allocated |
| 11–62 | Reserved | Up to four 13-byte events |

Each event holds a 32-bit sequence, a 32-bit uptime in milliseconds, a one-byte
kind, and a 32-bit value. Kinds 1 and 2 carry a Javelin physical key index,
kind 3 carries the canonical completed steno mask, and kind 4 cancels the
in-progress chord. Both counters wrap naturally. The queue holds 64 events.
When full, a discarded event still consumes a sequence. Poll replies that
contain fewer than four events drain the queue at the reported sequence.

Polling starts a volatile capture lease and renews it for one second. Stop
ends that lease for the matching identifier and connection. Expiry or a
change of identifier or connection starts a fresh sequence and discards queued
data. Active USB polling takes priority over Bluetooth. Bluetooth can take
over after the USB connection disappears or its lease expires. Only steno input passed to
onboard Javelin is captured. The host uses the completed chord for grading and
uses key timing only for a complete, gap-free chord trace.
