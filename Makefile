# Mawkin, the test cartridge. Needs dasm, Python 3 with numpy, scipy and Pillow, and Stella to play it.
all: ; python3 tools/build.py
run: all
	stella build/mawkin.bin
# Needs node, and Picture Cart in the folder beside this one with its packages installed
check: all
	node test/check.mjs
.PHONY: all run check picture
picture: all
	node tools/field.mjs
# Does listening pay? Two pretend players, one who never does
players: all
	node test/players.mjs
