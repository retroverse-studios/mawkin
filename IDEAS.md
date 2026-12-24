# Ideas

M marks Michael's. The rest were proposed by the model. Only the ones under "Agreed" are settled.

## Agreed

- A frightening game for the 2600 in first person: open ground and a building (M).
- Dark, with mist or haze, so that things are hard to see (M).
- Recorded sound for the atmosphere, as well as or in place of the console's own notes (M).
- The 6507 does the work. No ARM chip. A big cartridge is fine (M).
- A look at the scene comes in flashes, after the *Doctor Who* episode *Blink* (M).
- Build a small test first, in a field of scarecrows (proposed by the model, agreed by M).

- **Places, with one new rule each,** and not just more scarecrows (M asked for levels and different fields; the model proposed these, 2026-12-24). They are not called nights: five nights are Freddy's.
  1. The field. Built.
  2. The corn: you see one square, there are seven, and it rustles. Built, 2026-12-24.
  3. The orchard: two mawkins, with different footsteps. You can't watch both. Proposed.
  4. The house: the door is locked behind you, and through the window you count four scarecrows. Proposed.
- **Caught, you start again in the same place.** Built.
- A score: how many times you shut your eyes, fewest wins. Proposed.

## In the test cartridge

- The rule below, on a field of 7 by 7 with five scarecrows. One is the mawkin, and nothing about it looks different.
- **The key is in a scarecrow's pocket.** You have to go up to them, and searching one means looking away. Remember where they stood: the one that has moved is not a scarecrow.
- **The key clinks in the wind,** in four loudnesses, once you have stood in the dark for about half a second (proposed by the model, agreed by M).
- **Dark adds up.** Its next step comes after 44 frames of dark, however many blinks they are spread over (the same).
- **Searching brings it two steps closer,** so guessing at pockets is dear.
- The mist drifts in and out at random, for about a third of the game, and halves how far you can see. It used to come up when the mawkin was close, which was a sign on the screen.
- Your eyelids come down as your eyes sting, and your heart beats faster.
- It only takes you in the dark. Shut your eyes with it beside you and you hear its breath first, and less of it each time.

- **One sense at a time.** It needs the sound on, and says so. No signs on the screen to stand in for it, as they would take a sense away and mix it with the seeing you need (M, 2026-12-24).

## The rule to test

Hold fire: your eyes are open. You see the field, and what you see can't move. Your eyes sting, so you can't hold for ever. Let go: the screen is black, the recordings play, and it can move.

Why it suits the machine:

- Film to Atari already plays recorded sound, 7,850 samples a second, over a still picture, with no extra chip.
- A black screen needs almost no drawing, which leaves most of the processor for the sound and for working out what the scarecrow does.
- Wake Diver takes 11 to 14 TV frames to draw a new view. A blink hides that.
- Two samples fit in a byte, so sound takes about 4K a second.

All of this now runs together in the test cartridge.

## Taken from *Haunted House*, to be chosen from

- **Your light goes out when it is close.** There, a match blows out when a creature comes into the room. Here the mist did thicken, for a day. It was taken out, because it told your eyes what only your ears should know.
- **Looking costs you at the end.** There, matches never run out but are counted in the score. Here the count could be blinks: fewest wins.
- **Carry one thing at a time.** To pick up what you came for, you put down what keeps you safe.
- **Sounds that say where you are.** There, a stair tune rises or falls with you. Here, gravel, boards and tiles.
- **Lightning.** One flash shows the whole field, long enough to count the scarecrows.
- **One new rule for each level,** as its nine games do.

## Other ways to frighten

- Your footsteps stop, and then there is one more.
- Five scarecrows, and sometimes you count six.
- It learns which way you usually turn, and waits there.
- You can back away and keep watching, but you can't see what is behind you.
- GAME OVER appears, once, and you can still hear breathing.

- Once you have the key it clinks in your own pocket as you walk, and the mawkin hears it.

- **Finer dots for a close-up.** The 96-dot picture of Wake Diver and the labs fills the middle 60% of the screen, with black round it, which would suit this game (M, 2026-12-24). It shimmers, or has fine dark lines. Kept for later: M likes the look as it is. The place for it may be the face at the end.

## Turned down or doubted

- **A bar for how close it is** (M's idea, doubted by the model): it turns fear into a number. Dropped, as a sign on the screen like any other.
- **Smooth walking** (one of M's two suggestions): the model prefers stills, because the mind fills in what happened between them. Still open.

## Size

The cartridge is 64K, with 12K of it empty. The pictures are packed: 124 whole screens, and a few parts, in 17K. The sound is not, and takes 32K, so it is the place to look next if room is short. The orchard may fit in what is left; longer recordings might not. 3E still has to be tried on Michael's Harmony, UnoCart and PlusCart, with the test files in the AI Lab (`hands-on-ai-lab/tests/3e/HARDWARE.md`): forum posts disagree about what they can hold.

## Care

No rapid flashing: it can trigger seizures. Keep to fewer than three flashes a second.
