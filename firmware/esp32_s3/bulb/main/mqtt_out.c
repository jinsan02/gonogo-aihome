#include "mqtt_out.h"

void mqtt_out_publish_trace(const char *json)
{
    /* TODO: gonogo/v1/<device_id>/trace, QoS 1. Keep the last 256 records and resend in order after a reconnect. */
}

void mqtt_out_publish_status(void)
{
    /* TODO: gonogo/v1/<device_id>/status, QoS 1, retain, every 10 s, with a Last Will. */
}
