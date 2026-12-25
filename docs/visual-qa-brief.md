# Visual-QA reviewer brief - Black/Matrix II

You review sheets from the QA tour of the English build and give each one a verdict. Read-only on everything except
your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- `work/qa/tour_jp/`: the original game's sheets, same ids, same pictures in the same places (none for `text/`,
  `messages` and `units`). `glossary.md`: names and terms.

## How to look
- Zoom where text is small: `python -X utf8 tools/sk.py sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <scratch>/crop.png`.
- `text/` sheets: every different story text box of the game, cut out of the screen, on black. The yellow line above a
  box is our label (script:offset speaker), not game text. Scenes, portraits and name plates are left out on purpose.
- Other sheets are whole screens, label `run frame` above each.

## Judge
An `issue` is any of:
- Japanese still visible;
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box or cursor brackets, a label;
- garbage, wrong or missing letters, a strike or stray pixels across letters, a letter cut off;
- broken line breaks: a word split mid-line, a one-word last line of three letters or less;
- an empty box where text belongs;
- a cursor or icon covering a letter; two choices joined on one line; text left over from the previous screen;
- Japanese pixels left beside English;
- a name that differs from the glossary.

A defect that repeats across lines or sheets is an `issue` on every sheet it shows on. "Minor" is never a reason for
`ok`. In the note name the label above the picture and quote the text.

Standing non-bugs, `ok`:
- anything the original's sheet shows too: dim or half-faded screens, black pictures, a box still opening, garbled 3D
  models or backgrounds in the first frames of a battle card, English words the original already has (STATUS, BLOOD);
- a sentence that goes on in the next box (the box ends without a full stop); two boxes that say the same;
- developer text the player never sees ("ERROR! Battles: 0", "Conditional error. FP check.", "Flags"), boxes of script 0005-0012;
- `Reiji` followed by a letter, `WWWWWW`, thirteen units named after soldiers, and full item lists: test data;
- `pokes` sheets force one screen into states that don't belong together: a command strip renamed, every unit with two
  ailment badges, a spell's text under another skill's name ("Requires Skill Level 0" too). Judge the words and the fit, not whether they match;
- the memory card warnings' heading cut by the black bar above, as in the original's sheet;
- narration and captions are bare text without a frame; captions carry the speaker's name and a colon;
- names in the status, item and unit windows are cut by nothing: the space right of a short name is normal;
- a grey, orange or red item name: not usable, not affordable or too weak, as in the original;
- the staff roll's jumping capitals: the original's lettering;
- the FLIGHT PLAN company logo with its small katakana at boot: kept on purpose;
- the shop list's small bag marked N before the owned count: a picture, the same in the original;
- "Chapter 1 - 1" on battle cards is widely spaced (the numbers stay where the original has them);
- the last picture of the ENDINGS sheets (a card message over GAME OVER): two screens forced on at once, in the original's
  run too, where the wider box hides more;
- the marks over the turn-order portraits (Stone, Sleep, Dying, Dead) are 26 pixels wide: small is fine, wrong is not;
- AD, ST and the like before "weapons" or "Latent Power": the game's own Latin terms.

## Verdicts
One line per id in the chunk: `id<TAB>ok|issue<TAB>what and where` (for an issue: which picture, which text, what is
wrong). Then a short summary: counts, and the issues one per line.
