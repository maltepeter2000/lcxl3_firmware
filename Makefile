# Launch Control XL 3 firmware workbench (analysis only so far; nothing here writes to the device)
PY      ?= python3 -I
SYX     := firmware/original/lcxl3-firmware-1.2-1563-1282.syx
NAME    := lcxl3-1563-1282
OBJDUMP ?= llvm-objdump

all: build/$(NAME).elf

build/$(NAME).bin: $(SYX) tools/lcfw.py
	@mkdir -p build
	$(PY) tools/lcfw.py unpack $(SYX) $@

build/$(NAME).elf: build/$(NAME).bin analysis/symbols.txt tools/mkelf.py
	$(PY) tools/mkelf.py $< $@ --syms analysis/symbols.txt

verify:
	$(PY) tools/lcfw.py verify $(SYX)
	$(PY) tools/lcfw.py info $(SYX)

disasm: build/$(NAME).elf
	$(OBJDUMP) -d --triple=thumbv7em-none-eabi --mcpu=cortex-m4 $< > build/$(NAME).s
	@echo "build/$(NAME).s"

syx-from-capture:
	$(PY) tools/mmon2syx.py firmware/capture/lcxl3-reinstall-1.2-1563-1282.mmon build/from-capture.syx
	cmp build/from-capture.syx $(SYX) && echo "capture -> syx: identical"

clean:
	rm -rf build

.PHONY: all verify disasm syx-from-capture clean
