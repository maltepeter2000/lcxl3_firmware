# Launch Control XL 3 firmware

Analysis of the Novation **Launch Control XL 3** firmware (1.2, build 1563.1282), the same way as
`maltepeter2000/launchkey_firmware` for the Launchkey Mini MK4. So far nothing here changes or
flashes the device: the firmware is stored, unpacked, disassembled and documented, to drive the
LCXL3 from Pure Data (bela-workstation, `launchcontrol/`) and, if needed later, to patch it.

> The firmware belongs to Focusrite / Novation and the capture holds the device's serial number:
> **keep this repository private.**

## Contents

| Path | |
|---|---|
| `firmware/original/lcxl3-firmware-1.2-1563-1282.syx` | the update as Components sends it (never edit) |
| `firmware/capture/lcxl3-reinstall-1.2-1563-1282.mmon` | the MIDI Monitor capture it was rebuilt from |
| `tools/lcfw.py` | SysEx container: `unpack`, `pack`, `info`, `verify` |
| `tools/mmon2syx.py` | MIDI Monitor capture → `.syx` |
| `tools/mkelf.py` | raw image → ARM ELF (0x08008000, names from `analysis/symbols.txt`) |
| `analysis/NOTES.md` | how the firmware was captured, container, image, DAW protocol, findings |
| `analysis/symbols.txt` | named functions and data |

## Use

```
make            # build/lcxl3-1563-1282.bin and .elf
make verify     # CRC, unpack + pack byte-identical, header fields
make disasm     # build/lcxl3-1563-1282.s (llvm-objdump)
make syx-from-capture   # rebuild the .syx from the capture and compare
```

Python 3 only, no packages. `llvm-objdump` for the disassembly.

## Findings so far

- Same update container as the Launchkey Mini MK4; the app sits at 0x08008000 behind a 32 KiB
  bootloader (hold both Page buttons while plugging in USB).
- **Bitmaps on the display**: `F0 00 20 29 02 15 09 <35h|36h> <1216 bytes> F7` (stationary /
  overlay) or `… 6F <1216 bytes> F7`. The programmer's reference names the targets 20h / 21h,
  which the firmware ignores. Details: `analysis/NOTES.md`.

## Getting a new firmware version

See `analysis/NOTES.md`, "Getting the firmware": bootloader mode, MIDI Monitor spying on
`LCXL3 BL MIDI In` with a raised event limit, Components "Reinstall firmware", then
`tools/mmon2syx.py`.
