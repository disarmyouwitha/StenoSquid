#pragma once

#include <stdint.h>
#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

// Called only for physical events accepted by the onboard Javelin pipeline.
void steno_squid_overlay_key(uint32_t when, int index, bool pressed);
void steno_squid_overlay_chord(uint32_t when, uint32_t mask);
void steno_squid_overlay_cancel(uint32_t when);

#ifdef __cplusplus
}
#endif
