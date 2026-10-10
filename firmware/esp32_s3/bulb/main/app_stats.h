/* Counters and states that the status message reports. */

#pragma once

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/** OnOff commands that arrived over PASE (during commissioning) and were therefore not traced. */
uint32_t app_pase_commands(void);

/** OnOff commands that were not traced because the fabric of their session could not be resolved. */
uint32_t app_source_unresolved(void);

/** Number of fabrics the node is commissioned into. Takes the Matter stack lock. */
uint8_t app_fabric_count(void);

/** Wall switch presses since boot, counted after the debounce. Each press queues one LOCAL trace record. */
uint32_t app_button_presses(void);

/** true while the bulb pin reads back at its ON level. Read from the pin, not from the OnOff attribute. */
bool app_output_on(void);

#ifdef __cplusplus
}
#endif
