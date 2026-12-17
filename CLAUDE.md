# Launch Control XL 3 firmware workbench

Goal: keep and analyse the Novation Launch Control XL 3 firmware (1.2, build 1563.1282) so the
LCXL3 can be driven from Pd (bela-workstation `launchcontrol/`), and patch it later only if
the stock firmware cannot do what is needed. Sister project: `maltepeter2000/launchkey_firmware`
(Launchkey Mini MK4) – same container, same tool style; reuse its approach.

README.md is user-facing; technical findings go to `analysis/NOTES.md`, names to
`analysis/symbols.txt` (`<hex addr> <name> [func|data]`, rebuilt into the ELF by `make`).

## Rules

- `firmware/original/` and `firmware/capture/` are never edited. The capture holds the device's
  serial number and the image is Novation's: the repository stays private, nothing of it goes
  into public repositories or documents (bela-workstation only gets the protocol facts).
- Nothing is flashed. A patched image would need: `pack` (size + CRC), round-trip check, the
  bootloader protocol worked out (NOTES "Open"), and the user's explicit go-ahead.
- Python scripts run with plain `python3` (no dependencies).

## Target facts

- ARM Cortex-M4 (Thumb-2), image at 0x08008000, 131 687 bytes, initial SP 0x2000FFF8,
  Reset_Handler 0x08027D1D. Bootloader 0x08000000–0x08007FFF (not in the update).
- DAW SysEx dispatcher 0x080238DC; bitmap loader 0x0801253C takes targets 0x35 / 0x36 only.
- Disassemble: `make disasm` (llvm-objdump, `--triple=thumbv7em-none-eabi --mcpu=cortex-m4`);
  grep `build/*.s` for `bl 0x…` callers and literal-pool loads.
