/*
 * Host check of the trace/1 JSON written by the bulb node (common contract A.7.1).
 *
 *   cd firmware/esp32_s3/bulb
 *   cc -std=c11 -Wall -Wextra -Imain -o /tmp/host_trace_format test/host_trace_format.c main/trace_format.c
 *   /tmp/host_trace_format
 *
 * The records below are test inputs with the example identifiers of the contract.
 * They are not sources seen on a device.
 */

#include <stdio.h>
#include <string.h>

#include "trace_format.h"

static int s_failed;

static void expect(const char *name, const trace_record_t *record, uint32_t seq, double delta_t, const char *want)
{
    char got[TRACE_JSON_SIZE];
    trace_format(got, sizeof(got), "bulb-a1b2c3", "5e1f0a3c", seq, delta_t, record);
    if (strcmp(got, want) == 0) {
        printf("ok    %s\n", name);
        return;
    }
    s_failed++;
    printf("FAIL  %s\n  got : %s\n  want: %s\n", name, got, want);
}

int main(void)
{
    const trace_record_t case_off = {
        .source = TRACE_SOURCE_CASE,
        .command_kind = TRACE_COMMAND_OFF,
        .matter_command = "Off",
        .mono_ms = 12345,
        .pre_state = true,
        .post_state = false,
        .fabric_index = 2,
        .compressed_fabric_id = 0x7C14D2E09A6B3F58ULL,
        .subject = 0xB001,
    };
    expect("CASE Off", &case_off, 3, 1.502,
           "{\"schema_version\":\"trace/1\",\"device_id\":\"bulb-a1b2c3\",\"boot_id\":\"5e1f0a3c\",\"seq\":3,"
           "\"mono_ms\":12345,\"timestamp\":null,\"time_synced\":false,"
           "\"source_class\":\"CASE\",\"source_token\":\"case:7C14D2E09A6B3F58:000000000000B001\","
           "\"fabric_context\":\"7C14D2E09A6B3F58\",\"fabric_index\":2,\"case_peer_node_id\":\"000000000000B001\","
           "\"group_id\":null,\"auth_mode\":\"CASE\",\"command_kind\":\"OFF\",\"matter_command\":\"Off\","
           "\"local_input\":null,\"resolved_target\":\"ep1/OnOff\",\"pre_state\":true,\"post_state\":false,"
           "\"result\":\"SUCCESS\",\"delta_t\":1.502}");

    /* ON while already on: one command is one record even when the state does not change. */
    const trace_record_t case_on_unchanged = {
        .source = TRACE_SOURCE_CASE,
        .command_kind = TRACE_COMMAND_ON,
        .matter_command = "On",
        .mono_ms = 14345,
        .pre_state = true,
        .post_state = true,
        .fabric_index = 1,
        .compressed_fabric_id = 0x3A9F0C21B7D45E10ULL,
        .subject = 0xA001,
    };
    expect("CASE On, state unchanged", &case_on_unchanged, 4, 2.0,
           "{\"schema_version\":\"trace/1\",\"device_id\":\"bulb-a1b2c3\",\"boot_id\":\"5e1f0a3c\",\"seq\":4,"
           "\"mono_ms\":14345,\"timestamp\":null,\"time_synced\":false,"
           "\"source_class\":\"CASE\",\"source_token\":\"case:3A9F0C21B7D45E10:000000000000A001\","
           "\"fabric_context\":\"3A9F0C21B7D45E10\",\"fabric_index\":1,\"case_peer_node_id\":\"000000000000A001\","
           "\"group_id\":null,\"auth_mode\":\"CASE\",\"command_kind\":\"ON\",\"matter_command\":\"On\","
           "\"local_input\":null,\"resolved_target\":\"ep1/OnOff\",\"pre_state\":true,\"post_state\":true,"
           "\"result\":\"SUCCESS\",\"delta_t\":2.000}");

    const trace_record_t group_off = {
        .source = TRACE_SOURCE_GROUP,
        .command_kind = TRACE_COMMAND_OFF,
        .matter_command = "Off",
        .mono_ms = 402115,
        .pre_state = true,
        .post_state = false,
        .fabric_index = 1,
        .compressed_fabric_id = 0x3A9F0C21B7D45E10ULL,
        .subject = 0x0101,
    };
    expect("GROUP Off", &group_off, 97, 2.001,
           "{\"schema_version\":\"trace/1\",\"device_id\":\"bulb-a1b2c3\",\"boot_id\":\"5e1f0a3c\",\"seq\":97,"
           "\"mono_ms\":402115,\"timestamp\":null,\"time_synced\":false,"
           "\"source_class\":\"GROUP\",\"source_token\":\"group:3A9F0C21B7D45E10:0101\","
           "\"fabric_context\":\"3A9F0C21B7D45E10\",\"fabric_index\":1,\"case_peer_node_id\":null,"
           "\"group_id\":\"0101\",\"auth_mode\":\"GROUP\",\"command_kind\":\"OFF\",\"matter_command\":\"Off\","
           "\"local_input\":null,\"resolved_target\":\"ep1/OnOff\",\"pre_state\":true,\"post_state\":false,"
           "\"result\":\"SUCCESS\",\"delta_t\":2.001}");

    const trace_record_t local_off = {
        .source = TRACE_SOURCE_LOCAL,
        .command_kind = TRACE_COMMAND_OFF,
        .mono_ms = 181718,
        .pre_state = true,
        .post_state = false,
    };
    expect("LOCAL button, first record", &local_off, 1, 0.0,
           "{\"schema_version\":\"trace/1\",\"device_id\":\"bulb-a1b2c3\",\"boot_id\":\"5e1f0a3c\",\"seq\":1,"
           "\"mono_ms\":181718,\"timestamp\":null,\"time_synced\":false,"
           "\"source_class\":\"LOCAL\",\"source_token\":\"local:button0\","
           "\"fabric_context\":null,\"fabric_index\":null,\"case_peer_node_id\":null,"
           "\"group_id\":null,\"auth_mode\":\"LOCAL\",\"command_kind\":\"OFF\",\"matter_command\":null,"
           "\"local_input\":\"button_press\",\"resolved_target\":\"ep1/OnOff\",\"pre_state\":true,\"post_state\":false,"
           "\"result\":\"SUCCESS\",\"delta_t\":0.000}");

    printf("%s\n", s_failed ? "host_trace_format: FAILED" : "host_trace_format: all checks passed");
    return s_failed ? 1 : 0;
}
