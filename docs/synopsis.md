# Synopsis - Black/Matrix II

Plot, routes and late reveals, one section per chapter. The `scripts:` lines give the story-pass its files, in story
order. Scene-by-scene notes with every trap (who speaks in unlabelled lines, callbacks, wordplay) are in
`docs/story/*.md`; each section names its file. **Where those notes spell a name or term differently, `glossary.md` wins.**

The world: demons (black wings), angels (white wings) and wingless humans live in three worlds: Demon World, Heaven,
Human World. The humans have invaded the Demon World in God's name and hold the Demon Lord's Castle. The heroes are
demons. Reiji, "General Tempest", the strongest demon and younger brother of the Demon Lord Jenarose, died defending
her; he is revived without memories by his childhood friends Vidia and Gilvise. The story follows him as he gathers the
Quartet, retakes the castle and tries to bring Jenarose back.

Late reveals, never to be given away early:
- Jenarose and the Chief Archangel Meldiez made humanity together, long ago ("Project Matrix"). She gave the first
  humans half her power out of love; he despises them as failed creations. Ridiel looks like Jenarose because she
  inherited her factor. Early lines about "those children" and why Jenarose loves humans hint at this.
- Meldiez drives the war so that demons, humans and angels all perish and their power returns to God. He loves Jenarose.
- Reiji wiped his own memory as he died, to be free of his promise to her never to kill humans. The recurring dream
  ("...with that sword", "come on, kill me") is Jenarose; he loved her as more than a sister.
- Langer was killed by Meldiez with his little daughter Milulu, and is a corpse kept moving by Forester's Seed of
  Depravity. Until he tells it, he is only a human who wants revenge on the angels.
- Saphael is Elrazak's younger sister; their paired pendants let him find her. She did not betray Reiji.
- Gilvise is in love with Reiji. It shows in jokes and cut-off sentences long before he says it.
- Lance is an arbiter named Faust, who appears as the hidden boss.

Routes: scripts hold many variants of one scene (who is in the party, whose affection is highest). Variants stand one
after the other in the files; they are alternatives, not one conversation.

## System
Menus, tables, the world map and debug texts. No story.
scripts: code/*.json table/*.json scn/0005.json scn/0009.json scn/001?.json scn/002[0-4].json

## Chapter 1 - Awakening
Reiji wakes, kills a soldier with a wave of his arm, and is found by Vidia and Gilvise. They fight their way out of the
occupied Demon Lord's Castle past Commander Ridiel, who looks exactly like Jenarose (seen when her helmet breaks: until
then nothing says she is a woman). Notes: `docs/story/A.md`, events `docs/story/EV.md`, battles `docs/story/BT.md`.
scripts: scn/002[89].json scn/003[0-3].json scn/020[89].json scn/021?.json scn/022[0-5].json scn/031[2-4].json

## Chapter 2 - The Quartet
They look for the scattered Quartet: Parge, who hides because her Squeeze has weakened and she can at last hug the human
child Angela (Angela can die here, and Parge goes mad with grief); Uni, a childish butcher who plucks wings; and
Forester, vanished. Langer, a human who hates angels, may join. Saphael heals the wounded of all sides in a forest camp
and may be saved from Uni. Ridiel is beaten and captured, or driven off. Notes: `docs/story/B.md`, `EV.md`, `BT.md`.
scripts: scn/003[4-9].json scn/004?.json scn/005[0-6].json scn/022[6-9].json scn/023?.json scn/024?.json scn/025?.json scn/026?.json scn/031[5-9].json scn/032[0-4].json

## Chapter 3 part 1 - Among the wounded
Rogue demons attack the wounded humans Reiji shelters. Gilvise proposes to revive Jenarose, which needs the castle.
Ridiel, escorted back to her army, argues with Reiji about war and duty and begins to doubt. Notes: `docs/story/C_00.md`.
scripts: scn/005[7-9].json scn/006?.json scn/007[0-4].json

## Chapter 3 part 2 - The diversion
To draw the garrison out, the party strikes Parge's Castle, Uni's Castle and the human main camp. Langer tells Parge how
Milulu died. Vidia fears thunder: it was storming when Reiji left her to die at the castle. They meet Mariage, Forester's
clumsy automaton. Notes: `docs/story/C_01.md`.
scripts: scn/007[5-9].json scn/008?.json scn/009[0-5].json

## Chapter 3 part 3 - The castle
Forester joins. They retake the castle from Ridiel, whom a sudden light carries away. Vidia confesses to Reiji. He enters
Jenarose's Mindscape: she comes back, or chooses to sleep. Notes: `docs/story/C_02.md`, `EV.md`, `BT.md`.
scripts: scn/009[6-9].json scn/010?.json scn/011[0-2].json scn/027?.json scn/028?.json scn/029?.json scn/030[0-6].json scn/032[5-9].json scn/033[0-3].json

## Chapter 4 part 1 - Project Matrix
Reiji speaks to the assembled demons. The angels attack openly. Elrazak hits the hideout and Saphael looks like a spy.
Forester kidnaps Angela to make a perfect being, and Mariage dies shielding him. Notes: `docs/story/D_00.md`, `BT.md`.
scripts: scn/011[3-9].json scn/012?.json scn/013?.json scn/014?.json scn/015[0-4].json scn/033[4-9].json scn/034[01].json

## Chapter 4 part 2 - Spirit Breaker
The angels have Ridiel sacrificed by her own army, or Reiji saves her. Meldiez shows himself. A human raid with the Spirit
Breaker can kill Vidia or Jenarose for good. Reiji's memories may return. The party takes the Gate to Heaven. Notes:
`docs/story/D_01.md`, `BT.md`.
scripts: scn/015[5-9].json scn/016?.json scn/017?.json scn/018[0-5].json scn/034[2-8].json

## Chapter 5 - Heaven and the endings
Elrazak falls, then Meldiez. Eight endings: Saphael (peace, open gates), Revenge (Reiji exterminates humanity), Vidia
(Demon Queen), Ridiel (reconciliation with the Mother of humanity; she asks to be called Rie), Jenarose (he kills
everyone who claims her love), Gilvise (he dies by Reiji's sword saying he loved him), Normal, World's end. Notes:
`docs/story/EF.md`, `BT.md`.
scripts: scn/018[6-9].json scn/019?.json scn/020[0-2].json scn/0349.json scn/0350.json scn/037?.json

## Bonus battles and Faust
Free battles, the bank of battle lines and the hidden boss Faust at Gajumaru Temple, who speaks to the player through the
party about creators and worlds. Notes: `docs/story/BT.md`.
scripts: scn/0307.json scn/035[6-9].json scn/036?.json scn/0384.json
