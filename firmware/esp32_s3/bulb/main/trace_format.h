/* trace/1 JSON of one Interaction Trace record (common contract A.7.1). Plain C, no ESP-IDF. */

#pragma once

#include <stddef.h>
#include <stdint.h>

#include "worker.h"

#ifdef __cplusplus
extern "C" {
#endif

#define TRACE_JSON_SIZE 768

/** Write the record as one JSON object, field names and order as in the contract.
 *
 * `timestamp` is null and `time_synced` false until the node has a time source.
 */
void trace_format(char *out, size_t size, const char *device_id, const char *boot_id, uint32_t seq, double delta_t,
                  const trace_record_t *record);

#ifdef __cplusplus
}
#endif
