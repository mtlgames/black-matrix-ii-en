# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-12-25 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). Owner's standing answer. |
| D2 | 2026-12-25 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-12-25 | Credits | stay Japanese, translate | English. |
| D4 | 2026-12-25 | Abbreviations | engine work first (default), abbreviate | Skill default: full names and terms, engine work before shortening. |
| D5 | 2026-12-25 | Graphics text left in Japanese | none (default), list | None: translate all of it (titles, menus, banners, cards). The title logo is already in English. One exception: the Flight-Plan company logo (`SYSTEM/12.1`, small katakana under the English name) stays as it is, a trademark (agent's pick, D6). |
| D6 | 2026-12-25 | Specs and plans | need approval, pre-approved | Pre-approved; go through every checkpoint without asking. |
| D7 | 2026-12-25 | Existing saves | - | None provided; build the debug tool. |
| D8 | 2026-12-25 | Review agent | claude, codex, opencode, antigravity | `antigravity:gemini-4-neon-high` through `review_agent.py` (the harness's setting). |
| D9 | 2026-12-25 | Prequels | - | Our Black/Matrix + (`../black-matrix-en`) and Black/Matrix Zero (`../black-matrix-00`) are the reference for shared terms and context. Where the two disagree, record the pick in `glossary.md`. |
| D10 | 2026-12-25 | Publishing | - | The run stops at a built, verified release zip. No `gh release create`, no change to the repo's visibility. |
| D11 | 2026-12-25 | Names without an official spelling | Hepburn, reconstruct | No earlier patch exists. Spellings that Wikipedia's article gives are used, the rest reconstructed as Western names (agent's pick, pre-approved by D6). All in `glossary.md`. |
| D12 | 2026-12-25 | Terms where the prequels and this game meet | - | 魔王 Demon Lord (not King); 剣血 Sword-Blood as in Black/Matrix +; 待機型 Stance; 自由戦闘 Free Battle (agent's picks, D6). |
| D13 | 2026-12-25 | Artwork | overlay English, redraw | Redraw in the game's own style with free fonts, moving pieces of an atlas where English is wider (`tools/gfx_atlas.py`). Two-letter badges (Sp, Se, St, Pa, Po, Sl) only on the 20 px ailment tiles: no room for a word, the status window spells it out. |
| D14 | 2026-12-26 | Publish v1.0 | - | Yes, after a short human QA session ("all good. publish"). Replaces D10: repo made public like the released sibling repos, release v1.0. |
