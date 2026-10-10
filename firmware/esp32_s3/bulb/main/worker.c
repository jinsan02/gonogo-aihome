#include "worker.h"

#include <inttypes.h>
#include <stdio.h>

#include "esp_err.h"
#include "esp_mac.h"
#include "esp_random.h"
#include "freertos/FreeRTOS.h"
#include "freertos/queue.h"
#include "freertos/task.h"

#include "mqtt_out.h"
#include "nrf_link.h"
#include "trace_format.h"

#define TRACE_QUEUE_LENGTH 32

static QueueHandle_t s_queue;
static char s_device_id[16];
static char s_boot_id[12];
static uint32_t s_trace_dropped; /* for status.trace_dropped */

bool worker_enqueue(const trace_record_t *record)
{
    if (xQueueSend(s_queue, record, 0) != pdTRUE) {
        s_trace_dropped++;
        return false;
    }
    return true;
}

static void worker_task(void *arg)
{
    static char json[TRACE_JSON_SIZE];
    trace_record_t record;
    uint32_t seq = 0;
    uint32_t last_mono_ms = 0;

    for (;;) {
        xQueueReceive(s_queue, &record, portMAX_DELAY);

        /* TODO(gonogo_core): gn_tick(record.mono_ms) goes here, before the record is handled. */

        seq++;
        double delta_t = (seq > 1 && record.mono_ms > last_mono_ms) ? (record.mono_ms - last_mono_ms) / 1000.0 : 0.0;
        last_mono_ms = record.mono_ms;

        trace_format(json, sizeof(json), s_device_id, s_boot_id, seq, delta_t, &record);
        printf("TRACE %s\n", json);
        mqtt_out_publish_trace(json);

        /* TODO(gonogo_core): gn_on_record(), gn_features(), INFER_REQ over nrf_link, then risk and decision. */
    }
}

void worker_start(void)
{
    uint8_t mac[6];
    ESP_ERROR_CHECK(esp_read_mac(mac, ESP_MAC_WIFI_STA));
    snprintf(s_device_id, sizeof(s_device_id), "bulb-%02x%02x%02x", mac[3], mac[4], mac[5]);
    snprintf(s_boot_id, sizeof(s_boot_id), "%08" PRIx32, esp_random());

    s_queue = xQueueCreate(TRACE_QUEUE_LENGTH, sizeof(trace_record_t));
    nrf_link_init();
    xTaskCreate(worker_task, "worker", 4096, NULL, 5, NULL);
}
