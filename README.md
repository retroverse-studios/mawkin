# Mawkin

[![Five scarecrows in a misty field at night, and a farmhouse with a light in the window](site/assets/field.jpg)](https://mawkin.retroverse.studio/)

**[Play it in your browser](https://mawkin.retroverse.studio/)**, with the sound on.

A small test for a frightening game on the **Atari 2600**. A mawkin is an old country word for a scarecrow.

You are in a misty field at night. There are five scarecrows. Hold fire to keep your eyes open: while you can see it, it can't move. Let go and the screen goes black. Now you can hear it, and it can move.

One of the five is the mawkin. The key to the farmhouse is in another one's pocket. To search a scarecrow you have to put your hands in its coat, and to do that you look away. While your hands are busy, it comes closer.

So listen first. Stand in the dark for a moment, and the key clinks in the wind. The louder it is, the nearer you are.

Behind the farmhouse is **the corn**, the second place. It is taller than you are: you see one square ahead, there are seven scarecrows, and what walked in the field rustles here.

**Status, 2026-12-24:** a test cartridge with two places, 64K, with no extra chips. The corn is new, and is in the source but not yet in the ROM on the web page or in `downloads/`, which is the older one of 128K. The sounds in it are stand-ins made by arithmetic, until there are real recordings.

![What you can see from nine places in the field](docs/field.png)

## Play it

**You need the sound on.** You get one sense at a time: eyes open, you see and are deaf; eyes shut, you hear and are blind. So nothing on the screen stands in for a sound. What you hear in the dark is how you find the key and stay alive.

It plays [in your browser](https://mawkin.retroverse.studio/#play), or load [`downloads/mawkin.bin`](downloads/mawkin.bin) in Stella. `make run` builds it and opens Stella. The stick is the arrow keys and fire is the space bar.

| | |
| --- | --- |
| Fire, held | Your eyes are open. They sting after about six seconds and shut by themselves. Then let go, and press again |
| Fire, let go | Your eyes are shut. Listen for the key, and for its footsteps: both are louder the closer they are. A quick blink is too short to hear the key, and every moment of dark counts towards its next step. If you hear breathing, it is beside you |
| Left, right | Turn, with your eyes open |
| Up, down | A step forward, or back while still looking ahead |
| Up, against a scarecrow | Search it |
| Up, at the farmhouse door or the gate | Go through, if you have the key |
| Left, right or SELECT (F1 in Stella), on the title | Start in the field or in the corn |
| RESET (F2 in Stella) | Back to the title, and the field |

It never moves while you can see it. The mist drifts in and out, and means nothing. In the field, north is the farmhouse, east the church, south the telegraph poles, west the dead tree. Over the corn, north is the wind pump by the gate and south is the farmhouse.

## Use your own recordings

Put a `.wav` in `sounds/` in place of one of these, with the same name, and run `make`: `step-near`, `step-mid`, `step-far`, `breath`, `rustle`, `key` (when you find it), `clink-1` to `clink-4` (the key in the wind, from beside you to far off), and `corn-near`, `corn-mid` and `corn-far` (it pushes through the corn). Anything up to a second and a half can be played, and the cartridge has room for about three seconds more than it has now. Bold, close-up sounds come out best, as the console has 16 levels of loudness and about 7,860 samples a second.

## What the test has to answer

Is it scary with the lights off? One field, one scarecrow that moves, the hold-fire rule and about four recorded sounds should be enough to tell. And is it scarier when you can see less? That is what the corn is for.

`make check` plays it with no window and checks what a program can: the timing of every TV frame, that it never moves in plain sight, that the mist gives nothing away, and that the game can be won. `make players` sets two pretend players going, to see whether listening pays. `node test/players.mjs 14 corn` does it in the corn.

## Read

| File | What |
| --- | --- |
| [`MANUAL.md`](MANUAL.md) | How to play |
| [`IDEAS.md`](IDEAS.md) | The rule, why it suits the machine, and the ideas waiting to be chosen |
| [`PRIOR-ART.md`](PRIOR-ART.md) | The games and the television episode this learns from |
| [`JOURNAL.md`](JOURNAL.md) | How it came about, step by step |
| [`art/README.md`](art/README.md) | How the paintings were made |
| [`AI-USE.md`](AI-USE.md) | Which parts generative AI models made, what Michael did, and how the work is checked |

## The web page

`make site` builds the cartridge and refreshes everything in `site/`: the ROM, pictures of the screen, the box, the labels and the document pages. It needs [`landing-kit`](https://github.com/retroverse-studios/landing-kit) and Picture Cart in the folders beside this one, and pandoc, ImageMagick and Chrome. The page is published when `site/` changes on `main`.

## Who made this, and how

I have followed the Atari 2600 scene for years and I am not an expert on this machine. The people credited in [`PRIOR-ART.md`](PRIOR-ART.md) are. The code, pictures, stand-in sounds and documents here were made by generative AI models under my direction. The idea is mine, and I choose what the game is. [`AI-USE.md`](AI-USE.md) has the details.

## Licence

Code under the MIT licence ([`LICENSE`](LICENSE)). Documents, pictures and sounds under CC BY-NC-SA 4.0 ([`LICENSE-DOCS`](LICENSE-DOCS)). The IM Fell English type is under the SIL Open Font License (`tools/fonts/OFL.txt`).
