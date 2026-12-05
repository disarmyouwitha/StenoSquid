#include <errno.h>
#include <zephyr/device.h>
#include <zephyr/devicetree.h>
#include <zephyr/drivers/uart.h>
#include <zephyr/init.h>
#include <zephyr/kernel.h>
#include <zephyr/sys/reboot.h>
#if IS_ENABLED(CONFIG_RETENTION_BOOT_MODE)
#include <zephyr/retention/bootmode.h>
#endif
#include <dt-bindings/zmk/reset.h>

static void enter_bootloader(struct k_work *work) {
    ARG_UNUSED(work);
#if IS_ENABLED(CONFIG_RETENTION_BOOT_MODE)
    if (bootmode_set(BOOT_MODE_TYPE_BOOTLOADER) == 0) {
        sys_reboot(SYS_REBOOT_WARM);
    }
#else
    sys_reboot(RST_UF2);
#endif
}

static K_WORK_DEFINE(bootloader_work, enter_bootloader);

static void receive_command(const struct device *uart, void *context) {
    static const char command[] = "stenosquid-right-lab-bootloader";
    static size_t matched;
    static bool invalid;
    ARG_UNUSED(context);

    while (uart_irq_update(uart) && uart_irq_rx_ready(uart)) {
        uint8_t byte;
        if (uart_fifo_read(uart, &byte, 1) != 1) {
            break;
        }
        if (byte == '\n') {
            if (!invalid && matched == sizeof(command) - 1) {
                uart_irq_rx_disable(uart);
                k_work_submit(&bootloader_work);
                return;
            }
            invalid = false;
            matched = 0;
        } else if (!invalid) {
            if (matched == sizeof(command) - 1 || byte != command[matched]) {
                invalid = true;
            } else {
                ++matched;
            }
        }
    }
}

static int init_right_lab_bootloader(void) {
    const struct device *uart = DEVICE_DT_GET(DT_NODELABEL(squid_right_lab_uart));
    if (!device_is_ready(uart)) {
        return -ENODEV;
    }
    int result = uart_irq_callback_user_data_set(uart, receive_command, NULL);
    if (result == 0) {
        uart_irq_rx_enable(uart);
    }
    return result;
}

SYS_INIT(init_right_lab_bootloader, APPLICATION, CONFIG_APPLICATION_INIT_PRIORITY);
