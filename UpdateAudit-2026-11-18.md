# HunterLens source review — November 18, 2026

## Scope and evidence

Read all 29 pages of the live [Wowhead Forever Hunter Pets catalog](https://www.wowhead.com/forever/hunter-pets)
in a JavaScript-enabled browser. It contained 685 unique NPC IDs. Compared
those IDs with HunterLens 0.1.6's 813-entry catalogue: **zero missing NPCs**.
Saved the sorted ID baseline in `tools/wowhead_catalog_ids.txt` so a later
review can identify membership changes by ID instead of inferring from counts.

The 676-entry historical list was never saved, so this audit cannot identify
which exact nine IDs entered or left the website between the two counts.
The website has also documented removal of some NPC-owned pets, making a
count difference insufficient to establish the number of additions.

Compared selected recorded teaching entries, focusing on Forever creatures and
the areas the user has been testing. Twenty creatures had missing teaching
records. These are now reviewed overrides with links, spell IDs and date:

- Elmpaw; Galak Packhound; Plains Coyote; Sand Crawler; Low Plains Buzzard.
- Roving Tallstrider; Sootfur; High Plains Buzzard; Wildplains Huntress; Wildplains Patriarch.
- Plains Prowler; Shore Crawler; Hyjal Bear; Rustleaf Fox; Old Rusthowl.
- Nightsaber Guardian; Ta'shkal; Giant Moonstrider; Head Scratcher; Vale Screamer.

Only the site's **Known when tamed** records were used. **Can learn** lists
describe family eligibility and were excluded. Five previously unknown tamed
speeds were filled using explicit Faster Attack traits. Fifteen previously
unconfirmed catalogue entries now have recorded tame evidence. These are
website observations, not independent in-game confirmations by HunterLens.

Blind Screecher's displayed Sonic Blast 4 conflicts with its creature level
and the shipped spell requirement. It was left unchanged pending stronger
evidence. The review did not compare every skill or other field on all 685
creatures and does not claim the resulting bestiary is complete.

## Newer Forever Hunter Pets code

Reviewed the diff from bundled revision
`cab14793ffa660367e0ecd1d00409f1ff063ca0b` to
`3cdb5498ddc97f970221980ee5fa21b137488762` (November 18):

- `Core/Known.lua`: waits 1.5 seconds before reading training UI; checks all
  training-status filters; temporarily restores hidden filters only while
  collecting a new confirmed reading, then restores the user's settings.
- `Core/Survey.lua`: requires matching readings across two separate openings
  before accepting training requirements and costs; avoids treating a
  partially initialized or filtered window as complete evidence.
- `Core/Readings.lua` and `Core/Comm.lua`: validate and share family/ability
  reading fragments, limit received data, and retain bounded observations.
  Received fragments do not immediately change the in-game master data.
- `tools/build-data.mjs`: derives training-point costs within one reading,
  applies corroboration rules to shared values, reports changes and warns
  about decreasing level/cost requirements across ranks.
- `tools/eigene/erhebung.json`: restructures training readings into lists
  per family. `tools/data.json` and `Data/Data.lua` are unchanged.
- `Core/Observe.lua`, `Core/Sightings.lua` and `UI/Tooltip.lua`: unchanged.

HunterLens does not scan training windows, calculate training costs or share
observations. Its local tame recorder freezes the first readable pet spellbook
and stops pending reads on `TRAINER_SHOW`. No upstream runtime changes were
needed or copied for this update. The compact layout, Beast Lore cache and
personal tame observations are preserved.

## Validation

The Lua 5.1 suite includes a 685-ID catalogue comparison and checks that the
new Wildplains Patriarch data renders correctly, the held-back rank is absent,
and Vale Screamer does not inherit a generic family Bite entry. Existing
tooltip, taming, saved Beast Lore, scope and migration regressions also run.
Installation verifies copied files by SHA-256; in-game verification remains
necessary. This audit does not claim a live-game test was performed.
