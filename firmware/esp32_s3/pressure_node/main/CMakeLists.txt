idf_component_register(SRCS "pressure_main.c"
                       INCLUDE_DIRS "."
                       PRIV_REQUIRES esp_adc esp_timer esp_hw_support esp_psram)
