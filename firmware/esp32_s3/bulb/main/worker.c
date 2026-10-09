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

#define TRACE_QUEUE_LENGTH 32
#define TRACE_JSON_SIZE 768

static const char *const k_source_class[] = {
    [TRACE_SOURCE_CASE] = "CASE",
    [TRACE_SOURCE_GROUP] = "GROUP",
    [TRACE_SOURCE_LOCAL] = "LOCAL",
};

static const char *const k_command_kind[] = {
    [TRACE_COMMAND_ON] = "ON",
    [TRACE_COMMAND_OFF] = "OFF",
    [TRACE_COMMAND_TOGGLE] = "TOGGLE",
};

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

static void quoted_or_null(char *out, size_t size, const char *value)
{
    if (value) {
        snprintf(out, size, "\"%s\"", value);
    } else {
        snprintf(out, size, "null");
    }
}

/* trace/1, field names and order as in the common contract A.7.1 */
static void trace_format(char *out, size_t size, uint32_t seq, double delta_t, const trace_record_t *r)
{
    char cfid[20] = "";
    char token[64] = "local:button0";
    char fabric_context[24] = "null";
    char fabric_index[8] = "null";
    char peer_node_id[24] = "null";
    char group_id[12] = "null";
    char matter_command[40];
    char result[48] = "SUCCESS";

    if (r->source != TRACE_SOURCE_LOCAL) {
        snprintf(cfid, sizeof(cfid), "%016" PRIX64, r->compressed_fabric_id);
        snprintf(fabric_context, sizeof(fabric_context), "\"%s\"", cfid);
        snprintf(fabric_index, sizeof(fabric_index), "%u", (unsigned)r->fabric_index);
    }
    if (r->source == TRACE_SOURCE_CASE) {
        snprintf(token, sizeof(token), "case:%s:%016" PRIX64, cfid, r->subject);
        snprintf(peer_node_id, sizeof(peer_node_id), "\"%016" PRIX64 "\"", r->subject);
    } else if (r->source == TRACE_SOURCE_GROUP) {
        snprintf(token, sizeof(token), "group:%s:%04X", cfid, (unsigned)(r->subject & 0xFFFF));
        snprintf(group_id, sizeof(group_id), "\"%04X\"", (unsigned)(r->subject & 0xFFFF));
    }
    quoted_or_null(matter_command, sizeof(matter_command), r->matter_command);
    if (r->failure) {
        snprintf(result, sizeof(result), "FAILURE:%s", r->failure);
    }

    snprintf(out, size,
             "{\"schema_version\":\"trace/1\",\"device_id\":\"%s\",\"boot_id\":\"%s\",\"seq\":%" PRIu32
             ",\"mono_ms\":%" PRIu32 ",\"timestamp\":null,\"time_synced\":false"
             ",\"source_class\":\"%s\",\"source_token\":\"%s\",\"fabric_context\":%s,\"fabric_index\":%s"
             ",\"case_peer_node_id\":%s,\"group_id\":%s,\"auth_mode\":\"%s\",\"command_kind\":\"%s\""
             ",\"matter_command\":%s,\"local_input\":%s,\"resolved_target\":\"ep1/OnOff\""
             ",\"pre_state\":%s,\"post_state\":%s,\"result\":\"%s\",\"delta_t\":%.3f}",
             s_device_id, s_boot_id, seq, r->mono_ms, k_source_class[r->source], token, fabric_context,
             fabric_index, peer_node_id, group_id, k_source_class[r->source], k_command_kind[r->command_kind],
             matter_command, r->source == TRACE_SOURCE_LOCAL ? "\"button_press\"" : "null",
             r->pre_state ? "true" : "false", r->post_state ? "true" : "false", result, delta_t);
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

        trace_format(json, sizeof(json), seq, delta_t, &record);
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
