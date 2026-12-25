# Story reviewer brief - Black/Matrix II (PlayStation 2)

You read one chapter of a Japanese -> English fan translation straight through, in story order, the way a player meets
it. Batch reviewers already judged single lines; your job is what they can't see. Read-only: no edits, no commands, no
subagents. Everything you need is in this prompt. Your final message is the report.

## Inputs, in this order below
Glossary, style reference (voices), synopsis (plot, routes, late reveals), then the chapter: `>> id | speaker | JP` and
`EN`. Read ALL of it before judging.

- One entry is one screen page; sentences may run over several entries.
- The story branches. Scenes that follow each other in the file can be alternatives, so a contradiction between two
  scenes is an issue only if one player sees both.
- Speaker labels come from the script and are sometimes wrong. ① is the hero's name (default Reiji).

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent; nothing gives a later reveal away early.
- Voice: each character sounds like the same person all chapter and matches their style-reference row.
- Emotion: anger, fear, grief and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Accuracy only where a line breaks one of the above.

Report only what you can prove from the Japanese and the chapter. A wording you would merely prefer is not an issue.

## Report (exactly this shape)
### Issues
#### Critical
(continuity break, reveal given away, wrong speaker)
#### Important
(voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor
(at most 8)

One line each: `- id - JP words and what they mean - problem - EN: the full corrected English for that entry`
Write `none` under an empty heading.
### Assessment
`ok` (no Critical or Important) or `issue` - one sentence.
