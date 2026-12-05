#pragma once

#include <stddef.h>
#include <stdint.h>

namespace steno_squid_overlay {

constexpr uint8_t magic = 0xd3;
constexpr uint8_t version = 1;
constexpr uint8_t poll = 1;
constexpr uint8_t stop = 2;
constexpr size_t header_bytes = 11;
constexpr size_t event_bytes = 13;
constexpr size_t max_events = 4;
constexpr size_t report_bytes = header_bytes + max_events * event_bytes;

enum class Kind : uint8_t { down = 1, up = 2, chord = 3, cancel = 4 };

struct Event {
    uint32_t sequence;
    uint32_t milliseconds;
    Kind kind;
    uint32_t value;
};

inline uint32_t read32(const uint8_t *data) {
    return uint32_t(data[0]) | uint32_t(data[1]) << 8 | uint32_t(data[2]) << 16 | uint32_t(data[3]) << 24;
}

inline void write32(uint8_t *data, uint32_t value) {
    for (unsigned i = 0; i < 4; ++i) data[i] = static_cast<uint8_t>(value >> (i * 8));
}

inline void write_event(uint8_t *data, const Event &event) {
    write32(data, event.sequence);
    write32(data + 4, event.milliseconds);
    data[8] = static_cast<uint8_t>(event.kind);
    write32(data + 9, event.value);
}

} // namespace steno_squid_overlay
