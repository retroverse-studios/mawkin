# Mawkin, the test cartridge. Needs dasm, Python 3 with numpy, scipy and Pillow, and Stella to play it.
all: ; python3 tools/build.py
run: all
	stella build/mawkin.bin
# Needs node, and Picture Cart in the folder beside this one with its packages installed
check: all
	node test/check.mjs
.PHONY: all run check picture site
# The web page: the ROM, pictures of the screen, the box and labels, and the document pages. The paintings change only with
# python3 tools/compose_art.py
site: all
	cp build/mawkin.bin site/mawkin.bin
	cp build/mawkin.bin downloads/mawkin.bin
	node tools/shots.mjs
	python3 tools/site_art.py
	python3 tools/compose_print.py site/print
	node ../landing-kit/pages.mjs
	node ../landing-kit/pages.mjs check
picture: all
	node tools/field.mjs
# Does listening pay? Two pretend players, one who never does
players: all
	node test/players.mjs
# Plays the game on its web page. Needs Chrome, and Trailerwright in the folder beside this one
page:
	node test/page.mjs
.PHONY: page
