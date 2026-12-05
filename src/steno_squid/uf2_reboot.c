#include <cmsis_core.h>
#include <hal/nrf_power.h>
#include <dt-bindings/zmk/reset.h>

// On these nRF52 builds Zephyr's weak Cortex-M implementation ignores the
// reboot type. Give the Adafruit UF2 bootloader its marker before resetting.
void sys_arch_reboot(int type) {
    if (type == RST_UF2) {
        nrf_power_gpregret_set(NRF_POWER, 0, RST_UF2);
    }
    NVIC_SystemReset();
}
