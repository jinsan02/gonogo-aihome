/* Counters of the Matter side that the status message reports. Implemented in source_hook.cpp. */

#pragma once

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

#ifdef __cplusplus
}
#endif
