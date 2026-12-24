# Journal

What was asked, what came back, what was turned down and why, in the order it happened. Newest at the bottom. Where Michael's words are in quotation marks, only spelling and slips are changed. "The model" is the generative AI model in the session. This is the raw material for a `MAKING-OF.md` later. The full record of each session is kept on Michael's machine in `journal-raw/`, which is not in git.

## 2026-12-24, session 1: eyes open, eyes shut

**It began with *Five Nights at Freddy's*.** Michael asked: "Do you think we could do something like that on the Atari 2600? Some sort of open space with a building." He wanted it in first person, dark, with "mist or haze or something" so things are hard to see, and recorded sound for the atmosphere. He asked whether to animate the walking, as Last Spur does, or show a series of stills, "a flash to see and make a decision from there". He suggested a bar at the top for how close the ghost is. "Please think outside the box for ways to make this feel scary."

**The flash** came partly from *Doctor Who*: the statues in *Blink*.

**His limits.** The 6507 does the processing. Cartridge size matters little. Chips of the period are allowed, but not ARM.

**Came back.** One rule: hold fire to keep your eyes open, and what you see can't move; let go, and you can hear it, and it can. Stills in place of smooth walking. A misty field with a farmhouse and five scarecrows, where you sometimes count six. The model argued against the closeness bar, because it turns fear into a number.

**Agreed.** Michael said yes to a small test. He asked for a folder under git, a journal, and five names to choose from, and asked: "Any inspiration from *Haunted House*?"

**From *Haunted House*.** The model read its manual. The match that goes out when a creature comes in may replace the bar: the mist could thicken when it is close. The rest is in `IDEAS.md`.

**Found while looking.** *Night Watch at Wilford's*, by PixRuss, is a finished *Five Nights at Freddy's* for the 2600. The model had not known of it when it answered the first question. There are also scarecrow games on itch.io with the "only moves when unseen" rule. The part not found elsewhere is shutting your eyes to hear.

**Names offered.** Stock Still, Mawkin, Five in the Field, Count Them Again, The Long Paddock. *Hodmedod*, a dialect word for a scarecrow, was dropped: there is already a visual novel of that name about scarecrows.

**The name.** "Let's go Mawkin."

**Is it different enough?** Michael asked, about *Five Nights at Freddy's* and *Halloween Candy Hunt*. The model read their pages. From the first, yes: there you sit still and watch cameras. From the second, not yet: it is also in first person, with a scarecrow that moves only when unseen. So the test was given two things that game's page does not have. You are deaf with your eyes open, and one of the scarecrows you have to go up to and search is the mawkin.

**The first cartridge.** 128K, no extra chips. Pictures 40 blocks wide, with two sprites to sharpen the nearest scarecrow. The first pictures had blobs for scarecrows and a bright blue sky; they were made taller, leaner and greyer. The first face was a grinning skull, and became a blank sack.

**The model's mistakes.** The first check of the frame timing counted no frames and passed. Counted properly, some frames were a line too long. After being caught, you could not start again, and no check had tried. Both are fixed, and there are checks for them.

**Not real yet.** The sounds are stand-ins made by arithmetic. Michael asked for recordings.

**"Does this 'feel' unique enough game?"** The model said partly. It also said that the test had a hole: a player who blinked quickly never had to listen, so the best idea went to waste. It proposed a key you find by ear, and blinks that are not safe.

**Agreed, with a worry.** "Yes, add the clinking key and make quick blinks risky.... just worried Haunted House, Freddy port and the other scarecrow game, we're not really adding anything."

**Does listening pay?** Two pretend players, 20 games each. The one who never listens got in 14 times and was caught 6. The one who listens got in 19 times and was caught once, and searched 1.3 pockets a game against 2.1.

**The model's mistakes.** It had said it knew of no other game where you see or hear but never both. A better search found *Close Your Eyes* and *The Midnight Walk*, where you shut your eyes to hear a monster. `PRIOR-ART.md` has them now, with *SCP – Containment Breach*. No part of the main rule is new. What was not found elsewhere is the parts together, with the key and the odd one out.

**It needs sound.** Michael wants the sounds to be real recordings, and decided: "Okay to say can't play without sound."

**One sense at a time.** Michael on forcing the use of sound: "On-screen signs risk taking away a sense and mixing the vision needed to see in the dark." The model agreed, and by that rule its own mist was wrong: it came up when the mawkin was close, so your eyes learned what only your ears should. Now the mist drifts in and out at random and means nothing. In a test it was up in 7 of 25 looks with the mawkin close, and 10 of 36 with it far off.

**A manual,** the first one, for the test cartridge. Michael asked for the rule to be in it and in the README, and for the project to be pushed.

**The look stays.** Michael wondered about the finer dots of Wake Diver, with black round the edges, for zooming in. "I like the look at the moment... let's just keep the look we have now." It is in `IDEAS.md` for later.

**Public, with a page.** Michael: "Yes public now, create a landing page." He asked for artwork made as for the other games, a manual, box art, a cartridge label, a card on the 2600 site and a trailer. He set up the web address, and asked: "We will have a play in the browser like the others, correct?" Yes. The page also has a button that turns its own lights off, and three to hear the key from near and far.

**Painting scarecrows is hard.** Asked for scarecrows with blank sacks for faces, the image model painted grinning pumpkins. Asked for them on posts, it painted crucifixions and hanged men. Seen from behind, they were a person in a blue raincoat. Those were all thrown away. What worked was asking for the parts: an empty field, and scarecrows as flat black paper shapes, which can't have faces. A program puts five of them into the mist. One painted shape had come out standing on two boots with no pole. That one is the mawkin, and it is in the field on the box. The key had to be drawn by the program, as the model couldn't paint one.

**The trailer.** The game's rule gave it its shape: the music stops, the screen goes black, and you hear it walk. The footage is one real game, found by trying 36 different fields until the mawkin came straight up in a line. Michael watched it, said "looks good", and it went on the page.

**Waiting on.** Michael to play it with the lights off, and say whether it is scary. And recordings.

## 2026-12-24: the corn

**More places.** Michael asked what was next: "Are there different levels, more scarecrows, different fields etc?" There was one field. The model proposed places with a new rule each: the corn, an orchard with two mawkins, and the inside of the house. Michael: "Yes, build the Corn as the second place."

**Why the corn comes after the house.** Getting indoors was the end. Now a footstep follows YOU GOT IN, the same room comes back with the lamp out and the door open, and there is something standing in it: SO DID IT. You go out the back.

**Drawn the other way round.** In the field the scarecrows are black shapes on grey mist. In the first corn they were lost among the stalks. Now the corn is a thick gold wall and a scarecrow is a hole cut out of it. Its eyes are holes in the hole, so the corn shows through and they shine.

**Does listening pay there?** Two pretend players, 10 games each, who know only what they have seen. The one who never listens never got through. The one who listens got through 7 times. In the field, 12 games each, it was 8 and 12.

**Mistakes on the way.** The new code made one TV frame a line too long each time the game went back to the title: 77 processor cycles where a line has 76. The checks caught it, and it took three tries to be rid of it.

**It fits.** The cartridge is still 128K, with 2K empty. The next place won't fit.

**The trailer** was filmed before the corn. Its plan looks for the mawkin as the last of the five, and it is now the first, so the plan needs a change before it can be filmed again.

**Waiting on.** Michael to play the corn, before it goes on the page.

## 2026-12-24: half the size

**Why so big?** The corn filled the cartridge, and Michael asked why: "Why so large, is it the sound?" It was mostly the pictures. "Game seems very simple graphics so strange so large." He asked about the trick in *Pitfall!*, which builds its 255 screens from a few parts and never stores one.

**What was wrong.** Every place you can stand had a finished screen of its own in the cartridge, most of it empty or the same as its neighbours. The model had also told him that 64K would mean cutting a lot of pictures or sound. That was wrong, and measuring showed it.

**Packed.** Each strip of a picture is now kept once, and forty black rows are two bytes, not forty. The pictures went from about 80K to 17K and the cartridge from 128K to 64K, with 12K empty. Nothing was cut. The view is put together while the screen is black, so there was time to unpack it.

**Is it the same game?** The old cartridge and the new one were shown the same 1,176 views, in both places, and all seven still pictures. Every dot matched.

**A mistake on the way.** The first packed version crashed before the title. One instruction wiped the flag that says whether a strip is packed.

## 2026-12-24: a song

*While I Can See You*, a dark lullaby, is on the page, with a **Listen to the song** button near the top. Generative AI models wrote the words from this project's own documents and made the music and singing, and Michael picked it by ear from three takes. It belongs to [Third Voice](https://third-voice.retroverse.studio/). It is not on the cartridge.
