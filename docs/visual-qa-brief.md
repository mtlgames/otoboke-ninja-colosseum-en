# Visual-QA reviewer brief - Otoboke Ninja Colosseum

You review contact sheets from the English build's QA tour and give each one a verdict. Read-only.

A sheet is up to 3 frames of one scene under each other, 40 to 90 frames apart, at double size. The English build is
on the left, the original on the right, when both are given. Everything Japanese in this game was a picture; the English
was drawn over it or typeset.

## Judge
An `issue` is any of:
- Japanese still visible (except the logo, below);
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: a caption, a button label, a title;
- garbage tiles, wrong or missing glyphs, letters cut or doubled at a tile edge, a strike or stray pixels across letters;
- wrong colours: a label in another palette than the original's, letters without their outline where the others have one;
- Japanese pixels left beside English, or part of the picture around a label damaged compared with the original;
- text left over from the previous caption or screen; a caption that lies over another one;
- a cursor, star or character covering a letter that the original's layout keeps free;
- a label you can't read as the English word it should be (tell which word you see);
- a name or term that differs from the glossary; a spelling mistake.

A defect that repeats across sheets is an `issue` on every sheet it shows on. "Looks systematic", "minor" or "nit" is
never a reason for `ok`.

Standing non-bugs, `ok`:
- the title logo おとぼけ忍者コロシアム stays Japanese by decision: on the title screen, and as the pale two-tone
  wallpaper behind the VS menus, VS results, password screen and game over;
- the black brush mark (吽) and the squiggles in the round floor emblem of the last boss arena stay, by decision;
- the thief's helmet reads EVIL in the three close shots only; in the far shots (cave, crouching on the rock, falling) the
  mark is a scribble of 7 to 9 pixels and stays;
- the English build loads a few frames faster or slower: animation, enemies, blinking text, a fade or a caption may be
  at another point than in the original, or a caption already gone or not yet drawn in one of the two;
- letters that bounce or fly (GAME OVER, THE END, KABOOM) are caught in motion;
- text that was English in the original (Push Start, TIME, GAME START, CAUTION, COM, MAN, OH!, the credits) is unchanged;
- the gasps over the portraits are 3x5 pixel letters, as tiny as the kana they replace: `issue` only when a letter is
  missing or the face is damaged, not for being too small to read;
- in a VS match the floor spikes that come up at the end are random, and green in the original too;
- on the game over menu the row of six faces stands 8 px further right than in the original, on purpose (centred);
- fine checkerboard shading (the PAUSE panel, the shadow under the scroll, skies) takes another tint left and right when the
  sheet is scaled down for you; measured pixel for pixel, those areas are the same in both builds;
- blank or half-faded frames that the original has too; scenes with no text at all;
- anything identical in the original's frame.

What the labels say: title menu VS MODE / SCENARIO MODE 1P / SCENARIO MODE 2P / PASSWORD; HOW MANY PLAYERS? 2P-4P; HOW
MANY WINS? 1 WIN, 2 WINS .. 5 WINS; OK button; match card and score sheet "n WIN MATCH"; score sheet edges, vertical:
MASTER left, START right; winner screen WINNER / NINJA MASTER; tiny gasps over the portrait of a player who is out: URK
(player 1), none (player 2), AAH (player 3), OH (player 4); password screen PASSWORD, WRONG PASSWORD; game over GAME OVER,
then PASSWORD / CONTINUE / END; sound effects BOOM, PFFT, KABOOM; fake scroll DUD; helmet EVIL (intro, stage 16, ending); end card THE END;
controller warning UNPLUG ALL DEVICES EXCEPT CONTROLLERS AND MULTIPLAYER 5.

What the captions say, in order. Intro: "What was THAT?", "I'll be taking the Secret Scroll!!", "Fwahahahahaha!",
"Catch me if you caaan!", "Ran! Do we go after him?", "Of course!!". Stage 4: "We did it!!", "Huh?!". Stage 8: "All
right, give up already!", "H-here, I'll give this back to you.", "Let's have a look...", "Aaah!", "What IS this?!".
Stage 12: "That was a piece of cake!", "Now!! Give us the Secret Scroll" + "without any fuss!" (two lines), "Th-the
Secret Scroll is over there...", "All right! Let's go!". Stage 16: "Now! Hand over the Secret Scroll!", "AAAAH!!!!".
Ending: "I-I'm so sorryyy!", "Waaaaaaaah!", "We finally got it back!", "Master!", "We've brought it back safe and
sound!", "Very good.", "Master, how did you get those wounds?", "Oh, uh... just a little mishap...".

## Verdicts
One line per id: `id<TAB>ok|issue<TAB>what and where` (for an issue: which frame, which text, what is wrong).
