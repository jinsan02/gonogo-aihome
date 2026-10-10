/*
 * Go/No-Go pressure node (ESP32-S3 #2). No Matter.
 *
 * FSR406 with a 10 kOhm divider on GPIO1 (ADC1 channel 0, readable with Wi-Fi on).
 * Sampled at 20 Hz. Every 200 ms one pressure/1 message (common contract A.7.6)
 * carries the latest raw value and the mean of the last four samples.
 * The lying-down threshold is not decided here; the hub's automation B does that.
 */

#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>

#include "esp_adc/adc_oneshot.h"
#include "esp_err.h"
#include "esp_log.h"
#include "esp_mac.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "net.h"

#define PRESSURE_GPIO 1 /* common contract A.5 */

#define SAMPLE_PERIOD_MS 50
#define AVG_SAMPLES 4
#define SAMPLES_PER_MESSAGE 4

static const char *TAG = "pressure";

static adc_oneshot_unit_handle_t s_adc;
static adc_channel_t s_channel;
static char s_device_id[24];

static void device_id_init(void)
{
    uint8_t mac[6];
    ESP_ERROR_CHECK(esp_read_mac(mac, ESP_MAC_WIFI_STA));
    snprintf(s_device_id, sizeof(s_device_id), "pressure-%02x%02x%02x", mac[3], mac[4], mac[5]);
}

static void sensor_init(void)
{
    adc_unit_t unit;
    ESP_ERROR_CHECK(adc_oneshot_io_to_channel(PRESSURE_GPIO, &unit, &s_channel));

    const adc_oneshot_unit_init_cfg_t unit_cfg = {
        .unit_id = unit,
    };
    ESP_ERROR_CHECK(adc_oneshot_new_unit(&unit_cfg, &s_adc));

    /* 12 dB attenuation: full scale at about 3.1 V */
    const adc_oneshot_chan_cfg_t chan_cfg = {
        .atten = ADC_ATTEN_DB_12,
        .bitwidth = ADC_BITWIDTH_DEFAULT,
    };
    ESP_ERROR_CHECK(adc_oneshot_config_channel(s_adc, s_channel, &chan_cfg));
}

static void pressure_publish(uint32_t seq, uint32_t mono_ms, int raw, int avg)
{
    /* "value" repeats avg: the hub reads the sensor reading from a field of that name (PR #11 S3). */
    char json[176];
    snprintf(json, sizeof(json),
             "{\"schema\":\"pressure/1\",\"device_id\":\"%s\",\"seq\":%" PRIu32 ",\"mono_ms\":%" PRIu32
             ",\"raw\":%d,\"avg\":%d,\"value\":%d}",
             s_device_id, seq, mono_ms, raw, avg, avg);

    net_publish_pressure(json);
    printf("PRESSURE %s\n", json);
}

static void sample_task(void *arg)
{
    int window[AVG_SAMPLES] = {0};
    uint32_t samples = 0;
    uint32_t seq = 0;
    TickType_t wake = xTaskGetTickCount();

    for (;;) {
        int raw = 0;
        esp_err_t err = adc_oneshot_read(s_adc, s_channel, &raw);
        if (err == ESP_OK) {
            window[samples % AVG_SAMPLES] = raw;
            samples++;
            if (samples % SAMPLES_PER_MESSAGE == 0) {
                int sum = 0;
                for (int i = 0; i < AVG_SAMPLES; i++) {
                    sum += window[i];
                }
                pressure_publish(++seq, (uint32_t)(esp_timer_get_time() / 1000), raw,
                                 (sum + AVG_SAMPLES / 2) / AVG_SAMPLES);
            }
        } else {
            ESP_LOGW(TAG, "ADC read failed: %s", esp_err_to_name(err));
        }
        vTaskDelayUntil(&wake, pdMS_TO_TICKS(SAMPLE_PERIOD_MS));
    }
}

void app_main(void)
{
    device_id_init();
    sensor_init();
    ESP_LOGI(TAG, "%s: FSR406 on GPIO%d (ADC1 channel %d), 20 Hz, one message per 200 ms", s_device_id,
             PRESSURE_GPIO, (int)s_channel);

    net_start(s_device_id);
    xTaskCreate(sample_task, "sample", 4096, NULL, 5, NULL);
}
