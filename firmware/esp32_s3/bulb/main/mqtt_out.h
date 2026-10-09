/* MQTT output of the bulb node (common contract A.7). Placeholder: nothing is sent yet. */

#pragma once

#ifdef __cplusplus
extern "C" {
#endif

void mqtt_out_publish_trace(const char *json);
void mqtt_out_publish_status(void);

#ifdef __cplusplus
}
#endif
