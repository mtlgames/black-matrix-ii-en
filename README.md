# Black/Matrix II English translation

Unofficial English fan translation of **Black/Matrix II** (PlayStation 2, Flight-Plan / NEC Interchannel, 2002): the
source text and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Translation status

| Part | Status |
|---|---|
| Dialogue / story | Done |
| Menus, items, skills, system messages | Done |
| Title screen, logos, graphics with text | Done |
| Name entry | Done (Latin letters) |
| Credits roll | Done |

Tested in PCSX2 2.8.2 from a cold boot; not yet played through by a person. How to apply the patch, and the patched
image's hashes, are in the release zip's README.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (disc-dependent tests skip when the disc image is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md`, `docs/status.json` | Rulings with their reasons; current progress and open bugs; each phase's check and whether it passed. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched disc

Needs Python 3.12+ and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/black-matrix-ii-en
cd black-matrix-ii-en
# copy your dump to: rom/Black-Matrix II (Japan).bin (and .cue)
#   (675,703,728 bytes, SHA-1 51355e0e5309ed7ced934e570893400dbd42ee08,
#    MD5 b52077f11c067326d22736d239ef6dc3; the build refuses any other dump, see rom.sha1)
python -X utf8 tools/build.py                          # -> build/black_matrix_ii_en.bin + .cue
python -X utf8 tools/check.py                          # tests + text lint
python -X utf8 tools/release.py --version 1.0 --force  # patch + zip in release/ (needs the QA results in work/)
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is the publisher's and is included only so
the translation can be checked against it. Black/Matrix II is (c) 2002 Flight-Plan / NEC Interchannel; this project is
not affiliated with them. Do not share patched discs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
