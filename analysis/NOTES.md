# Launch Control XL 3 firmware – notes

Firmware 1.2, build 1563.1282 (Components, December 2026). Device inquiry answer:
`F0 7E 00 06 02 00 20 29 48 01 00 00 01 02 0C 1B F7` (family `48 01`, version bytes `01 02 0C 1B`).

## Getting the firmware (2026-12-17)

Components does not offer an update for current firmware, and the file is not downloadable. It
was captured while Components reinstalled it:

1. LCXL3 into the **bootloader**: hold both Page buttons while plugging in USB. The ports are
   then `LCXL3 BL MIDI In` / `LCXL3 BL MIDI Out` ("Launch Control XL MK3 Bootloader").
2. **MIDI Monitor** (snoize): Preferences > General, raise the number of kept events (default
   1000 cuts the capture; the update is ~8 200 messages with the acks). A **new** window after
   changing it. Sources: no inputs; *Spy on output to destinations* > `LCXL3 BL MIDI In`.
3. Components > **Reinstall firmware** (no Play press needed in bootloader mode).
4. Save the document (`.mmon`); `tools/mmon2syx.py` rebuilds the `.syx` from the messages sent
   to the bootloader (`make syx-from-capture` checks it against the stored file: identical).

SysEx Librarian cannot do this (it only records what devices send), and MIDI Monitor's spy
needed its driver allowed first.

## Container

The same as the Launchkey Mini MK4 (`maltepeter2000/launchkey_firmware`, `tools/lkfw.py`, here
`tools/lcfw.py`): `F0 00 20 29 00 <cmd> … F7`; `71` start (`02 15` + version `01 02 0c 1b 0a 02`),
`7C` info (size, CRC-32/MPEG-2), `72` data (37 7-bit bytes = 32 image bytes), `73` the first 32
bytes last. 4115 data blocks. `make verify`: CRC ok, unpack + pack byte-identical.

The bootloader acknowledges each block with `F0 00 20 29 00 72 <n lo> <n hi> 00 F7` (7-bit
counter) and the end with `F0 00 20 29 00 73 7F 7F 7F F7`. Before and after, Components asks
`F0 00 20 29 00 42 …`; the answer carries the device's serial number (in the capture file –
keep the repo private).

## Image

- ARM Cortex-M (Thumb-2), linked at **0x08008000**, 131 687 bytes, ends 0x08028267.
- Initial SP 0x2000FFF8, Reset_Handler 0x08027D1D.
- USB strings: `LCXL3 @ MIDI`, `DAW In/Out`, `To DIN Out`, `To DIN Out 2`, `HID`, `Easy Start Drive`.
- Source-file strings: serstor_hw.c, extdata_device.c, extdata_upn.c, confsys.c.

## DAW protocol (SysEx `F0 00 20 29 02 15 <cmd> …`)

`daw_sysex_dispatch` 0x080238DC (r1 = message incl. F0, r2 = length incl. F0 and F7):

| cmd | handler | what |
|---|---|---|
| `02` | 0x0802398C (separate) | DAW mode on / off, echoes `9F 0C 7F/00` |
| `04` | inline | display config `<target> <config>` |
| `06` | 0x0801FF18, 0x08020020 | text `<target> <field> <ASCII>`; bit 6 of the field byte triggers the display |
| `09` | 0x0801253C | bitmap `<target> <1216 bytes>` |
| `6F` | 0x0801253C with target 0x35 | bitmap on the stationary display |

**Bitmap** (`display_bitmap_load` 0x0801253C): accepts only target **0x35** (53, stationary) and
**0x36** (54, overlay); the programmer's reference says 20h / 21h, which the firmware ignores
(no picture, no answer). Needs ≥ 0x4C0 = 1216 bytes after the target: 64 rows × 19 bytes, 7
pixels per byte, bit 6 = leftmost pixel, top row first. The loader writes them into a
page-organised frame buffer (pointer at 0x20000028: 8 rows per byte, 128 bytes per page). The
answer is built from the template `F0 00 20 29 02 15 09 F7` at 0x08023984 (the reference prints
`… 09 7F F7`) and sent from 0x080125EA once the display took the picture. Confirmed on the device 2026-12-17 with `09`/53, `09`/54 and `6F`.

## Measured on the device (bela-workstation `launchcontrol/README.md`)

Buttons CC 37–52 (ch 1), Solo/Arm 65, Mute/Select 66, Page 106/107, Track 103/102, Play 116,
Record 118, Shift CC 63 ch 7; faders CC 13–20 ch 16 = row 1 absolute → row 1 relative (77–84);
a device mode change (CC 30 ch 7) drops row 1's relative setting.

## Open

- Bootloader update protocol in detail (for flashing a patched image; not needed so far).
- The `04` config bits and the arrangements in the firmware.
