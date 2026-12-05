# Maintaining StenoSquid

StenoSquid is a working product in maintenance mode. Preserve normal typing,
split operation, saved keymaps, and personal dictionaries. Prefer small,
reversible fixes and scoped features. Revisit architecture or feasibility only
when the owner requests it or a defect requires it.

Start with the README and the relevant active specification in docs/. Completed
research, plans, bench reports, and prototypes are historical. They are not
required reading for routine changes.

Run the focused host tests for the change. Compile the affected board when
changing firmware, board configuration, or keymaps. Comprehensive regression and
build matrices belong in CI. Use hardware checks for behavior CI cannot prove
and report which checks actually ran.

Flash only the requested hardware. Identify the target by its application USB
serial and verify the bootloader volume before writing. Preserve settings and
dictionary storage. See [lab flashing](docs/lab-flashing.md).

## Software bootloader is required

Every StenoSquid keyboard firmware version, including every everyday, diagnostic,
and measurement build, must provide its half's USB software bootloader command.
Left uses "native_install lab-bootloader" over USB HID. Right uses
"stenosquid-right-lab-bootloader" over USB serial. Keep both in ordinary builds.
Do not make them depend on an optional lab fragment or publish firmware that
requires pressing RESET for the next update. CI must check the generated
configuration and linked firmware for both halves of each supported board and
fail when a command is missing. Standalone hardware probes are exempt.
