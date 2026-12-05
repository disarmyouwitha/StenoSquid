# Manager over USB and Bluetooth

Open `StenoSquidManager.html` in Chrome or Edge. Plug in the left half over USB
or pair the keyboard in your computer's Bluetooth settings, then click
**Connect**. Manager uses the existing HID pairing, shows the active
connection, and prefers USB when both are available. Select **Reconnect** after
plugging in or unplugging USB to switch transports.

| Operation | USB | Bluetooth |
| --- | --- | --- |
| Scan Memory, dictionary controls, entry edits, exports, full backup | Yes | Yes |
| Compact a dictionary, Compact Memory and Reclaim | Yes | Yes |
| Install or remove factory dictionaries | Yes | Yes. Large transfers show a speed warning. |
| Preview and import dictionary JSON | Yes | Requires USB |
| Merge compact dictionaries | Yes | Requires USB |
| Preview USB Repack, Repack, and restore the original backup | Yes | Requires USB |
| Initial provisioning and Reprovision | Yes | Requires USB |
