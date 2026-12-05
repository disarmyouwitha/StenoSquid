# StenoSquid

StenoSquid is in **maintenance mode**. Keep the current firmware and storage formats working, fix regressions, and add narrowly scoped features when requested. See [maintenance guidance](AGENTS.md).

✅ZMK Wireless Keyboard\
✅Javelin / PloverHID steno\
🤌🍇 Wireless dictionary editing\
🦑 Practice with just your keyboard!\
📚 Tested: 900,000+ total stored entries on 16 MB! *(Over 3mil on 64MB!)*

**Firmware for `Boardsource Wireless Corne SMT` && https://github.com/disarmyouwitha/StenoSquid-PCB** \
(But it should work with any nRF52840 microcontroller + a 16 MiB `Adafruit #5634` QSPI breakout!)

![Pop](assets/screens/pop-hi.png) — ![Tape](assets/screens/tape-shortcut.png) — ![Practice](assets/screens/practice-menu.png) — ![BuildUp](assets/screens/drill-build-reveal.png) — ![XPk](assets/screens/results-xp.png)

[ZMK](https://github.com/zmkfirmware/zmk) handles the keyboard, Bluetooth, power management, and keymap editing. \
[Javelin](https://github.com/jthlim/javelin-steno) handles onboard steno translation.

## How to Install
1. ⭐ **[Download your bundle](https://github.com/disarmyouwitha/StenoSquid/releases/latest)**: **`boardsource.zip`** or **`nicenano.zip`**. Extract it and flash its **`Left.uf2`** and **`Right.uf2`** to the matching halves. *(Use with or without a nice!view, Practice uses the display.)*
2. Open **`StenoSquidManager.html` in Chrome** (or Edge). No installation needed.
3. Plug the **Left half into USB**, click **Connect** in Manager, and allow the browser to access your keyboard.
4. In **Set up Dictionaries**, choose the factory dictionaries you want and click **Install selected Dictionaries**. Confirm the initial setup, which prepares the external dictionary pool, and keep USB connected until Manager reports that the keyboard is ready.

#### Use offline `StenoSquidManager.html` to edit translations, import/export dictionaries and manage memory~
*(Also available online @ [https://ranna.ink/StenoSquidManager.html](https://ranna.ink/StenoSquidManager.html))*\
<sub>We also offer compatibility with [Javelin Steno Tools](https://lim.au/#/software/javelin-steno-tools) for basic dictionary tools.</sub>

## Keyboard Modes

| Mode | Output |
| --- | --- |
| **Qwerty** | Ordinary keyboard input through ZMK. |
| **Numpad** | Arrow keys, a number pad, and Bluetooth controls. Hold the middle left thumb to use it. |
| **Javelin** | Onboard dictionary translation, including spelling rules, repeat, and undo. Works with Plover closed. |
| **Plover** | Raw steno strokes sent over Plover HID to Plover on the computer, using Plover's dictionaries. |
| **Practice** | Offline practice drills using only your keyboard, no PC required! |

## Factory Dictionaries

| Dictionary | Compiled size |
| --- | ---: |
| Personal dictionary | Live journal (varies) |
| Lapwing Commands | 3.4 KiB |
| Lapwing Numbers | 2.6 KiB |
| Lapwing UK Additions | 199.5 KiB |
| Lapwing Proper Nouns | 253.4 KiB |
| Lapwing Base | 1.75 MiB |
| Plover Base | 2.23 MiB |

The full factory set contains 291,403 entries. A test stored 918,000 compiled entries across 16 dictionaries on 16 MiB of flash.

You can set active dictionary and priorities in `StenoSquidManager.html`. Selections and personal edits survive reboot and firmware updates. With every dictionary disabled, Javelin outputs literal outlines such as `KAT`.

## Practice Mode

From the Javelin or Plover layer, tap the outer right thumb

| Drill | Prompts | Checks |
| --- | ---: | --- |
| WORDS | 10 | Ten different words from a verified pool of 300 common Lapwing words, weighted toward mistakes, slow answers, and less-recent practice. |
| LEFT | 30 | Random left-hand keys. |
| RIGHT | 30 | Random right-hand keys. |
| COLUMNS | 30 | Paired keys: TK, PW, HR, FR, PB, LG, TS, DZ, AO, and EU. |
| Build-Up | 10 | Build K → KA → KA-T, reveal CAT, then repeat KA-T with CAT visible. |
| Multi- | 10 | Ten distinct two-stroke words from 20 verified common Lapwing outlines. |
| SPEED | 10 / 30 seconds | Ten distinct words from the 300-word pool, with immediate advancement and a live countdown. |
| TROUBLE | 10 | Focused repetitions of words your saved history marks as difficult. |


## ZMK Studio
ZMK Studio edits the keymap over USB (or Bluetooth with the Desktop app)!

Javelin and Plover HID bindings have separate parameters for the visible key label and the actual steno key. Change the steno identity to change what a key sends.

Saved Studio keymaps take precedence over the source keymap. To load updated defaults, use **Restore stock settings**, which replaces saved keymap edits. Renamed layers appear on the nice!view after a layer change. Only the first nine characters are sent across the split, and only plain ASCII.

https://zmk.studio/

## Default Keymap 

### Qwerty

![Qwerty layer with tap and hold actions](assets/keymap/qwerty-3084f385c4c6.svg)

### Numpad

![Arrows and number pad layer with Bluetooth and Practice controls](assets/keymap/numpad-73da1dd8421b.svg)

### Javelin

![Onboard Javelin layer with Lapwing number key and Practice toggle](assets/keymap/javelin-68ed47c7832b.svg)

## External Flash Map
**`StenoSquidManager.html`** shows the current memory layout.

<img width="1166" height="568" alt="image" src="https://github.com/user-attachments/assets/a951050e-f7cb-4e96-8e83-7bb13f1018c6" />


## Handwired Nice!Nano Diagram
This diagram shows my tested handwired nice!nano configuration.

![StenoSquid left-half matrix, flash and passive wiring](assets/StenoSquid_wiring.png)

**External flash requires six unused, high-frequency-capable GPIOs** for QSPI (CS#, CLK, IO0–IO3), a GND connection, and a suitable switched 3.3 V supply.

The GPIO assignments are configurable in firmware, so **you don't have to use the exact pins shown**. However, your wiring must match your firmware configuration. Other keyboards may not expose enough suitable pins.

**Components used in the handwired build**
- [Adafruit #5634 QSPI breakout](https://www.adafruit.com/product/5634)
- [10 kΩ resistor](https://www.amazon.com/dp/B07HDGX5LM)
- [100 nF ceramic capacitor](https://www.amazon.com/dp/B07X5XTDPB)

The 10 kΩ resistor connects CS# to the flash's switched 3.3 V supply. The 100 nF capacitor connects across flash VCC and GND, close to the flash chip. Both are nonpolarized.

Wire the Adafruit #5634's exposed IO2 and IO3 pads directly. [Adafruit pinout](https://learn.adafruit.com/adafruit-qspi-dip-breakout-boards/pinouts)

## License

StenoSquid’s own code is available under the [0BSD license](LICENSE).
The Javelin steno engine is licensed under PolyForm Noncommercial 1.0.0. Dependencies and dictionary sources retain their respective licenses. [Javelin license](https://github.com/jthlim/javelin-steno/blob/22726675b2dcf3b8b6ba1e20898f25e324b2260a/LICENSE.txt)

Every everyday firmware build includes a USB software bootloader command on both halves. [USB update instructions](docs/lab-flashing.md).
