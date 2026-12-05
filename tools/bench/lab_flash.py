#!/usr/bin/env python3
"""Flash a StenoSquid UF2 and wait for the target to return over USB.

Current StenoSquid firmware exposes a USB software bootloader command on both
halves. The helper requests UF2 mode, copies the update, and verifies USB return.

    python3 tools/bench/lab_flash.py path/to/firmware.uf2 [--serial USB_SERIAL] [--drive PATH]

On macOS, use --right with the Boardsource right half's USB serial number to request bootloader
mode through the right half's dedicated serial interface.
"""
import argparse
import errno
import os
from pathlib import Path
import plistlib
import shutil
import string
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/dictionaries"))


def uf2_drives():
    """Mounted volumes that look like a UF2 bootloader (they carry INFO_UF2.TXT)."""
    roots = []
    if os.name == "nt":
        roots = [Path(f"{letter}:/") for letter in string.ascii_uppercase]
    elif sys.platform == "darwin":
        roots = list(Path("/Volumes").iterdir())
    else:
        for base in ("/media", "/run/media", "/mnt"):
            base = Path(base)
            if base.is_dir():
                for root in base.iterdir():
                    roots.append(root)
                    try:
                        roots.extend(root.iterdir())
                    except OSError:
                        pass
    found = []
    for root in roots:
        try:
            if (root / "INFO_UF2.TXT").is_file():
                found.append(root)
        except OSError:
            pass
    return found


def wait_for(predicate, seconds, label):
    deadline = time.time() + seconds
    while time.time() < deadline:
        value = predicate()
        if value:
            return value
        time.sleep(0.5)
    raise SystemExit(f"Timed out waiting for {label}.")


def mac_usb_serial_present(serial):
    registry = plistlib.loads(subprocess.check_output(["ioreg", "-a", "-l", "-p", "IOUSB"], timeout=3))
    entries = registry if isinstance(registry, list) else [registry]
    while entries:
        entry = entries.pop()
        if entry.get("USB Serial Number") == serial and entry.get("USB Product Name") != "BS Keyboard":
            return True
        entries.extend(entry.get("IORegistryEntryChildren", []))
    return False


def request_right_bootloader(serial):
    try:
        from serial import Serial
        from serial.tools.list_ports import comports
    except ImportError:
        raise SystemExit("Install pyserial to use the right lab USB port.") from None

    ports = [port.device for port in comports() if port.serial_number == serial]
    if len(ports) != 1:
        raise SystemExit(f"Expected one right lab USB serial port for {serial}, found {len(ports)}.")
    with Serial(ports[0], 115200, write_timeout=3) as port:
        port.write(b"\nstenosquid-right-lab-bootloader\n")
        port.flush()


def single_uf2_drive():
    drives = uf2_drives()
    if len(drives) > 1:
        raise SystemExit("Multiple UF2 drives are mounted. Identify the intended half before flashing.")
    return drives[0] if drives else None



def left_console_tools():
    dictionary_tools = Path(__file__).resolve().parents[1] / "dictionaries"
    sys.path.insert(0, str(dictionary_tools))
    import import_personal

    return import_personal


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("uf2", type=Path)
    parser.add_argument("--serial", help="USB serial number of the keyboard (needed when two halves are plugged in)")
    parser.add_argument("--drive", type=Path, help="the bootloader drive, if the board is already in the bootloader")
    parser.add_argument("--right", action="store_true", help="Use the right lab USB serial bootloader command")
    args = parser.parse_args()
    if args.right and not args.serial:
        parser.error("--right needs the exact right half's USB serial")
    if args.right and sys.platform != "darwin":
        parser.error("--right currently verifies the USB return on macOS")
    if not args.uf2.is_file() or args.uf2.suffix.lower() != ".uf2":
        raise SystemExit(f"Not a .uf2 file: {args.uf2}")

    drive = args.drive
    serial = args.serial
    verify_mac_usb = sys.platform == "darwin" and serial is not None and (drive is not None or args.right)
    if drive is None:
        existing = uf2_drives()
        if existing:
            raise SystemExit(f"A UF2 drive is already mounted ({existing[0]}); pass --drive {existing[0]} to flash it.")
        if args.right:
            request_right_bootloader(serial)
        else:
            with left_console_tools().open_console(serial) as console:
                serial = console.serial
                reply = console.command("native_install lab-bootloader", timeout=5)
            print(reply)
            if not reply.startswith("OK"):
                raise SystemExit("The installed firmware did not accept the left USB bootloader command.")
        drive = wait_for(single_uf2_drive, 30, "the UF2 bootloader drive")
        if args.right and "Board-ID: NRF52840_KB" not in (drive / "INFO_UF2.TXT").read_text():
            raise SystemExit(f"{drive} is not the Boardsource UF2 bootloader.")
    elif not (drive / "INFO_UF2.TXT").is_file():
        raise SystemExit(f"No UF2 bootloader at {drive}.")
    elif verify_mac_usb and mac_usb_serial_present(serial):
        raise SystemExit(f"USB serial {serial} is still running its application. Check which half is in the bootloader.")
    print(f"copying {args.uf2.name} to {drive}")
    copy_error = False
    try:
        shutil.copyfile(args.uf2, drive / args.uf2.name)
    except OSError as error:
        # macOS can report either error when the bootloader ejects during the final write.
        if sys.platform != "darwin" or error.errno not in (errno.EIO, errno.ENXIO) or not serial:
            raise
        copy_error = True
        print("macOS reported an I/O error during the UF2 copy. Waiting for the same keyboard to return.",
              file=sys.stderr)
    time.sleep(2)

    def back():
        if (drive / "INFO_UF2.TXT").is_file():
            return False
        if verify_mac_usb:
            return mac_usb_serial_present(serial)
        try:
            return left_console_tools().usb_console_devices(serial)
        except Exception:
            return None

    wait_for(back, 40, "the keyboard to enumerate again")
    if copy_error:
        raise SystemExit("The keyboard is back on USB. Check the installed firmware to confirm the flash.")
    print("flashed; the keyboard is back on USB")


if __name__ == "__main__":
    main()
