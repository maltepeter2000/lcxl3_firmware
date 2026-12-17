#!/usr/bin/env python3
"""Rebuild the firmware .syx from a MIDI Monitor (.mmon) capture of a Components update.

MIDI Monitor must spy on the output to the device (Sources > Spy on output to destinations >
"LCXL3 BL MIDI In" while the LCXL3 is in bootloader mode) and keep enough events (>= 10 000).
Only the update messages sent to the device are kept: F0 00 20 29 00 <71|7C|72|73> ... F7.

usage: mmon2syx.py capture.mmon out.syx [--to NAME]   (NAME: part of the destination, default "BL MIDI In")
"""
import argparse
import collections
import plistlib

UPDATE_CMDS = (0x71, 0x7C, 0x72, 0x73)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mmon")
    ap.add_argument("syx")
    ap.add_argument("--to", default="BL MIDI In")
    a = ap.parse_args()

    doc = plistlib.load(open(a.mmon, "rb"))
    objs = plistlib.loads(doc["messageData"])["$objects"]        # NSKeyedArchiver
    recs = [o for o in objs if isinstance(o, dict) and "data" in o and "originatingEndpoint" in o]
    out, cmds = bytearray(), collections.Counter()
    for r in recs:
        ep = objs[r["originatingEndpoint"].data]
        data = objs[r["data"].data]                                 # without F0 / F7
        if not (isinstance(ep, str) and ep.startswith("To ") and a.to in ep):
            continue
        if data[:4] == b"\x00\x20\x29\x00" and len(data) > 4 and data[4] in UPDATE_CMDS:
            out += b"\xF0" + data + b"\xF7"
            cmds[data[4]] += 1
    print(f"{len(recs)} messages in the capture; kept " +
          ", ".join(f"{c:02x}: {n}" for c, n in sorted(cmds.items())))
    if cmds[0x71] != 1 or cmds[0x7C] != 1 or cmds[0x73] != 1:
        raise SystemExit("incomplete: need one 71 (start), one 7C (info) and one 73 (last); "
                         "raise MIDI Monitor's event limit and capture again")
    open(a.syx, "wb").write(out)
    print(f"{len(out)} bytes -> {a.syx}")


if __name__ == "__main__":
    main()
