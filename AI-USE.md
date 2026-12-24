# How AI was used to make Mawkin

Some people in the Atari 2600 scene would rather not play or support games made with AI. This page is here so they can decide with the facts in front of them. It will be updated as the game is built.

## Where the project is

A test cartridge with two places, the field and the corn, started on 2026-12-24.

## What generative AI models did

- **Design.** Proposed the hold-fire rule, the scarecrows and most of the ways to frighten. [`IDEAS.md`](IDEAS.md) marks which ideas are mine.
- **Name.** Proposed Mawkin, among others.
- **Code.** Wrote the 6507 assembly, the scripts that build the cartridge, and the program that tests it.
- **Art in the game.** Drew every picture, in a script (`tools/art.py`).
- **Paintings.** An image model painted the parts of the pictures on the box, the web page and the trailer. A program written by a model put them together. [`art/README.md`](art/README.md) has the words and the settings.
- **Box, labels and web page.** Wrote the words, the layout and the code.
- **Trailer.** Wrote the script, planned how the game is played in it, and made the music and the voice.
- **Sound.** Made the stand-in sounds by arithmetic, in a script (`tools/stand_in_sounds.py`). They are not recordings.
- **Text.** Wrote these documents and the manual.
- **Research.** Searched for earlier games, and read the *Haunted House* manual.

## What I did

I brought the idea: a frightening first-person game for the 2600, after *Five Nights at Freddy's* and the *Doctor Who* episode *Blink*, with darkness and mist, recorded sound, and scenes seen in flashes. I asked that the 6507 do the work, with no ARM chip. I agreed to the scarecrow field as the first test, pointed to *Haunted House*, chose the name, and asked whether it was different enough from the games it resembles. I asked for more places, and chose the corn from the ones a model proposed. I decided that it needs the sound on, with no signs on the screen in its place.

I am a long-time watcher of the 2600 scene who makes things with AI. I am not an expert on this machine. The people credited in [`PRIOR-ART.md`](PRIOR-ART.md) are.

## The song

*While I Can See You*, the song on the game's page, is not in the cartridge. Generative AI models wrote its words, from the game's manual and README, and made its music and singing. Michael Borck picked it by ear from three takes. [How the song was made](https://third-voice.retroverse.studio/making-of.html) is told in the Third Voice project, which keeps a song for each game.

## What AI did not make

The games and the television episode this learns from, credited in [`PRIOR-ART.md`](PRIOR-ART.md), the [dasm](https://dasm-assembler.github.io/) assembler, the [6502.ts](https://github.com/6502ts/6502.ts) emulator that the tests run on, and the [Stella](https://stella-emu.github.io/) emulator. The game plays on the web page in 6502.ts too. The type on the page and the box is [IM Fell English](https://fonts.google.com/specimen/IM+Fell+English), by Igino Marini. Playing recorded sound by setting the volume thousands of times a second is an old trick on this console.

## How the work is checked

I will play the cartridge in Stella, in the browser, and from a Harmony cartridge on a real Atari 2600, early in the build and again when it is finished. I also have an UnoCart and a Wi-Fi cartridge and plan to test on those. I check the work by playing it. I do not review the code line by line; the automated checks below do that job.

`make check` plays the cartridge with no window for about 150,000 TV frames, in both places. It checks that every frame has 262 lines, that the mawkin never moves in plain sight, that recorded samples are exactly two lines apart, that the mist gives nothing away, that the fields are fair, that both places can be got through, and that one leads to the other and back to the title. `make players` plays it as two pretend players, to see whether listening for the key pays.

Mistakes may remain. If you find one, please [open an issue](https://github.com/retroverse-studios/mawkin/issues) or send a pull request.

## The project history

Commits made with a model's help carry a co-author line. Treat the whole project as made with AI help.

More of this kind of work is at [2600.retroverse.studio](https://2600.retroverse.studio/) and [worlds.retroverse.studio](https://worlds.retroverse.studio/), and the way of working is the subject of the book [*Design the Game, Direct the AI*](https://michael-borck.github.io/design-the-game-direct-ai/).
