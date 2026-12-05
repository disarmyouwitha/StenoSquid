# USB software bootloader

Every StenoSquid keyboard build includes a USB command for entering the UF2
bootloader. Everyday, diagnostic, and measurement builds use the same commands.
The restart preserves dictionary flash, bonds, and saved keymaps.

| Half | USB interface | Bootloader command |
| --- | --- | --- |
| Left | Javelin HID console | `native_install lab-bootloader` |
| Right | USB serial | `stenosquid-right-lab-bootloader` followed by a newline |

The left command replies `OK Entering the UF2 bootloader` and reboots after the
reply. The right serial command reboots directly. Both are wired USB commands.
On nRF52 builds without Zephyr boot-mode retention, StenoSquid writes the UF2
marker before resetting the controller. The Studio **Bootloader** binding uses
the same reboot path.

Use the matching UF2 and check which half owns the drive before copying. With
the command already present, the macOS Boardsource workflow is:

```sh
python3 tools/bench/lab_flash.py Boardsource-Left.uf2 --serial LEFT_USB_SERIAL
python3 tools/bench/lab_flash.py Boardsource-Right.uf2 --right --serial RIGHT_USB_SERIAL
```

The helper uses `hidapi` for left USB HID and `pyserial` for right USB serial.
For a half already in UF2 mode, pass the verified `--drive` rather than issuing
the command again. An installed firmware that predates the command needs one
initial recovery flash through that board's existing bootloader entry method.

CI checks the generated configuration of both halves before packaging release
firmware. Standalone hardware probes are outside the keyboard release matrix.
