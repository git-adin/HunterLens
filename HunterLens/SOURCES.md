# Data provenance

Bundled snapshot: **2026-12-12**. The packaged manifest pins the changed
TrueshotLodge creature and ability tables and the Forever Hunter Pets 1.6.0
observation export. The Blind Screecher rank mismatch remains excluded by review.
Earlier map-specific exclusions are retained and three newly reported exclusions are scoped to their recorded maps. The Vuldren Alpha exclusion is a scoped
upstream report. Wowhead and TrueshotLodge also list tame evidence for this NPC,
and the tooltip gives current character evidence precedence. Existing independently reviewed observations are
retained in the override list. The manifest records the exact input hashes. Bloodsnout and Broodmother Valraxx
are absent from both current source inputs. Petopia corroborates
[the Valraxx removal](https://forums.wow-petopia.com/viewtopic.php?t=27397&start=40).
The archived Wowhead ID list is retained as historical evidence.

All 29 pages of Wowhead's live JavaScript Hunter Pets tool were read, giving
685 distinct NPC IDs; all 685 already exist in this addon's broader catalogue.
The ID baseline is retained in `tools/wowhead_catalog_ids.txt` for future diffs.
The earlier 676-entry ID list was not retained, so the exact nine historical
additions cannot be identified from the count alone. This check compared all
catalogue IDs and selected teaching records, not every field of all beasts.
Original Classic comments are not Forever verification.

## Reviewed website addition

Juvenile Vuldren (NPC 250873) knows Bite Rank 1 (spell 17253) when tamed,
according to both [Petopia Forever's Bite teacher list](https://www.wow-petopia.com/forever/abilities.php#bite)
and [Wowhead's Forever Hunter Pets listing](https://www.wowhead.com/forever/hunter-pets).
The addon snapshots did not list this skill. This small factual addition is
stored with evidence and review date in `tools/reviewed_overrides.json`; it is
applied by the generator and included in the source manifest. No website prose,
artwork or bulk database is incorporated.

Petopia's speed listing agrees with the stored rounded speeds for Broken Tooth
(1.0 s), The Rake (1.2 s), and Starving Mountain Lion (1.2 s). Petopia explicitly
cautions that some Forever information remains based on beta observations.
No other creature correction was made from this spot check.

## November 18 review

Twenty additional creature teaching records, fifteen tame confirmations and
five previously missing tamed speeds were added from entries explicitly marked
**Known when tamed** in the live [Wowhead Forever catalog](https://www.wowhead.com/forever/hunter-pets).
Each has NPC ID, spell IDs, review date and source links in
`tools/reviewed_overrides.json` and the packaged manifest. Existing catalogue
members can have newly documented skills without being newly added creatures.
The snapshot date now represents the most recent combined source review.

Blind Screecher's listed Sonic Blast 4 was held back: its listed level 41-42
is below the shipped rank's pet-level requirement of 48. More evidence is
needed before overriding that mismatch. No generic family Can learn list
was imported as a beast's teaching list. No website UI code or artwork is used.

The newer Forever Hunter Pets code adds repeated-confirmation checks for
complete Beast Training lists, accounts for hidden trainer filters, delays
reading while the training window settles, and exchanges validated training
readings. These concern training availability and costs. Its tame recorder,
wild-beast observation and tooltip modules are unchanged. HunterLens does not
read trainer lists or exchange observations, so none of those changes was
ported. Full review notes: `UpdateAudit-2026-11-18.md` in the development folder.

## Bundled addon sources

The snapshot is generated from two open-source Forever-specific projects:

1. [TrueshotLodge](https://github.com/chazlander/TrueshotLodge), revision
   `9cf79532d5f294b9b756241cc6b1e98190f82eb6` (2026-12-07).
   Inputs: `data/NPCs.lua` and `data/Abilities.lua`. MIT license, Copyright
   (c) 2026 chazlander. This supplies the broad creature catalogue, English
   ability names, skill ranks, teaching NPC associations, explicit untameability
   reports, and speeds specifically marked `speed_tamed`. A catalogue entry
   alone is not treated as a confirmed tame.
2. [Forever Hunter Pets](https://github.com/Jazzman1976/Forever-Hunter-Pets),
   revision `ed9930deee57b1b595d46ce8fd688e173dcff601` (2026-12-07).
   Input: `tools/data.json`, from the 1.7.0 source update. MIT license, Copyright
   (c) 2026 Elmar Höfinghoff. This supplies explicit teaching confidence,
   additional recorded skill ranks, innate speed traits when no recorded tamed
   speed exists in the first source, and map-scoped exclusions.

Full license notices are in `TrueshotLodge-LICENSE.txt` and
`ForeverHunterPets-LICENSE.txt`. Upstream explains its own collection methods;
HunterLens does not independently certify every report.

Only names, NPC IDs, families, tame flags, skills, ranks, required levels,
confidence, speed data and exclusions are retained. Player names, map points,
UI code, communication code and artwork are not included. No original Classic
attack speed is substituted for a missing Forever tamed speed.

An explicit second-source confidence value overrides the first source's
association for the same creature and spell. Estimated or refuted associations
from the second source are not added. An unmarked first-source association is
shown as recorded data, rather than as independently verified fact. Missing
skills are not a confirmed negative. Recorded skills can vary or be corrected
in future upstream exports.

The source manifest records input SHA-256 hashes and counts. The build script
is `tools/build_data.py` in the HunterLens development folder. To rebuild, check
out the exact revisions above, install the development dependency `lupa`, then
run `python tools/build_data.py <TrueshotLodge> <Forever-Hunter-Pets> --checked-date YYYY-MM-DD`.
Only the data chunks run in an isolated offline Lua environment; upstream addon
runtime code is not loaded into HunterLens.

Runtime API reference: [Blizzard UI source mirror](https://github.com/Gethe/wow-ui-source/tree/classic/Interface/AddOns/Blizzard_APIDocumentationGenerated).
The Forever projects' tooltip integrations were also inspected for client
specifics (Interface 16001, TooltipDataProcessor, secret values and owned unit
tooltip lines). The addon has not yet been tested inside a running game.
