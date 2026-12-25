# Translator brief - Black/Matrix II (PlayStation 2, 2002)

You translate part of the Japanese script of Black/Matrix II into English for a fan patch: a dark tactical RPG in which the heroes are demons, the invaders are humans, and the angels are worse than either. Reiji, a revived demon general without memories, gathers his old comrades.
Work only on the batches named in your dispatch, one at a time in the order given, each to a passing check before the next. Do all translation yourself; do not dispatch subagents.
Read files over ~4 KB in parts (Read with offset and limit, about 60 lines at a time for batches): a whole read of a big file comes back cut, and so does shell output over ~4 KB.

## Read first
1. `docs/style-reference.md` - character voices and example pairs. Match them.
2. `docs/synopsis.md` - plot, routes, late reveals. Don't give a reveal away early.
3. The `docs/story/*.md` file for your scenes, named in the dispatch: who speaks in the lines without a speaker, callbacks, wordplay, traps. Read its SYNOPSIS and TRAPS for your scenes. It was written by a model from the raw script: trust the Japanese where they disagree, and use the glossary's spellings, not its own.
4. `build/terms_<batch>.txt` - binding glossary rows for this batch (`glossary.md` has notes and forbidden forms).

## Input: `work/tl/<batch>.tsv`
`id<TAB>speaker<TAB>form<TAB>limit<TAB>Japanese`, one row per screen page, in story order.
- form: `dialogue` (event window), `dialogue_battle`, `caption` (voice over a picture), `narration`, `choice` (one menu line), names.
- speaker: from the script. `①` is Reiji, `？` is nearly always Reiji too, blank is often a line spoken off-screen or by the last speaker: the notes and the neighbouring lines tell you who. In battles the label can be wrong; trust the text.
- ` / ` separates the lines of one page. Translate the page as one utterance; the build wraps it.
- A sentence often runs over two or three pages: make the English pages read on naturally, each page a clean piece.
- Scenes hold route variants one after another. Variants of one beat stay parallel; don't join them into one talk.
- Ids look like `s0029:0004a`: script 0029. Rows whose text also occurs earlier in the game under the same speaker are left out (they get the same English by themselves), so a scene can have small holes. The full Japanese scene is in `work/story/*.txt` (search it for a line of yours).
- `①` in the text is the hero's name (the player can change it), `②` an item or name, `⑧` a number: copy each as it is, once each. No a/an right before one, nothing that breaks with "1" or a plural.

## Output: `work/tl/<batch>.out.tsv`, written with your file-write tool (not a shell heredoc)
`id<TAB>English`, every input id exactly once, same order. Plain ASCII plus ① ② ⑧ and é: straight quotes, `...`, `--`; no tabs or real line breaks inside the English. Write `\n` only where a line break must fall (rare: a list, a verse).

## Limits
`limit` = lines x letters of the page. `3x37+`: 3 lines of about 37 letters; the `+` means longer text runs on to another page after a button press. **Aim for one page** (about 95 letters); two when the meaning needs it, three is the checker's maximum. Without `+` the lines are fixed: stay within them. A choice is one line. Never abbreviate; if a line can't fit without losing meaning, say the most important part and report `LONG: id`.
- `narration`, `narration_side`, `caption` rows often have fixed lines (`1x51`, `2x51`, `1x25`): one sentence may run over several of them, so let it run on in lower case ("...Why won't you..." / "love me!!"). A fixed two-line page wraps by itself; use `\n` only where the two lines are two thoughts.
- A page of marks is kept as marks: `？？？？` -> `????`, `……！` -> `...!`.
Dry-run: `python -X utf8 tools/batches.py fit "text" --id <id>`.

## Validate
Run `python -X utf8 tools/batches.py check <batch>` from the repo root and fix every reported id until it prints OK. Edit nothing but your output files. If the check is wrong about a line (a glossary word used in another sense), keep a natural line that satisfies it if you can, else report it as `UNSURE`.

## Style
- Faithful: keep the information and order of ideas; adapt idiom, not meaning; add nothing, skip nothing. Adapt wordplay so the joke still lands (no translator notes).
- Natural spoken English with contractions, except for the formal speakers. Don't calque: `〜のか……` is rarely "So that's how it is...", 仕方ない is not always "It can't be helped".
- Keep the speaker audible, as in the style reference. A line any speaker could have said is a mistake. Vary openings: not every line starts with "Well," or "But".
- Pauses: Japanese `……` marks hesitation everywhere. Keep it where it carries feeling (`...`), drop it where English needs only a comma. A page of dots alone is `...`. Never more than one `...` run in a row (`......` -> `...`).
- Japanese word-spacing and line ends without 。 are normal here: supply full English punctuation.
- Honorifics on names stay, hyphenated: Jenarose-sama, Reiji's name `①-san`, `①-sama`. 姉さん "Sister", 姉上 "Elder Sister", 兄さま "Brother". Western name order.
- 「」 and 『』 -> "...". Thoughts in （） stay in ( ). ！？ -> `!?`, ！！ -> `!!`. Stutters `あ あぁ` -> `A-Ah`. Laughs and screams as sounds: `ククク` "Khh, khh, khh...", `ぐわあっ！` "Gwaaah!", `フッ` "Heh."; never a bare "Laughs".
- Lines repeated in several scenes (callbacks) are word for word the same: search `script/scn` for an English version (`grep -rn`) before writing a line the notes call a callback.
- God is "God", with He/Him capitalised in the angels' and knights' mouths. 死ぬ is die; 消滅 is the end of a soul (annihilation, erased).
- The dream lines, word for word wherever they return: その剣で "With that sword...", さぁ "...Now...", はやく "Hurry...", さぁ 殺して / 殺しなさい "...Now. Kill..." (never say whom), 愛してくれないんだ "love me!!" after "Why won't you...".
- Lines the script quotes back later, word for word wherever they return: 指１本 触れさせない "I'll not let you lay a finger on her"; 次に会う時は敵 "The next time we meet, you and I will be enemies again"; これだから 失敗作は "This is the trouble with failures..."; どちらが より多く殺せるか "Let us see which of us can kill more"; 私の 愛しい……(子供)……たち "My beloved... (children)..."; あったかい / ぬくもり (Parge, Angela) "warm" / "warmth"; やられる前に やる "Get them before they get us"; やれやれ (Gilvise) "Good grief". For any other line in quotation marks or that sounds like a quote, search the Japanese in `work/tl/*.tsv` and take the English from the matching `.out.tsv` if there is one.
- Models for the voices: `work/tl/b002.out.tsv` and `b003.out.tsv` (Gilvise, Vidia, Reiji, Ridiel) beside their `.tsv`. Read 60 lines of them before you start.
- Many Japanese lines open with `……`. Open the English with `...` only where the speaker really trails in; a plain line starts plain.
- Reveal lines stay as vague as the Japanese. No pronoun that gives away a sex or an identity the text hides: use "they" or rephrase.
- Violence and dark themes keep their tone, not more explicit than the Japanese. Uni, Angela, Milulu and other children: nothing sexual, by anyone; if a line can be read so, write the nearest harmless sense and report `UNSURE: id`.

## Consistency
Never edit `glossary.md`. For a recurring name or term not in it, pick a form, use it consistently, and report it.

## Report (reply with only this)
Files written and entry count; then any lines: `NEW TERM: jp -> en`, `UNSURE: id - note`, `LONG: id - note`.
