# HunterLens 0.1.27

0.1.27 adds pet skill observations and a reported attack speed for the
Kurzen War Panther, plus updates to tameability exclusions.

0.1.26 refreshes Forever tame records, attack speeds and teaching confidence.
Vuldren Alpha's old map exclusion is cleared after a confirmed tame.

0.1.16 restores the original separate-row alignment from 0.1.11: each skill
is right-aligned using the game's native tooltip columns, with Teaches shown
once and learned tags retained. Custom frames and alignment updates are removed.

0.1.15 removes the repeated text repositioning that caused bouncing. Teaching
skills use a tooltip-inserted frame with its own left-aligned text and reserved
height. Native tooltip text fields are no longer moved or reformatted.

0.1.14 anchors every skill name to the same column reference, including the
first skill, and preserves that alignment when the native tooltip refreshes.

0.1.13 fixes the overlapping skill text introduced in 0.1.12. Skills use
separate native tooltip rows, with their names anchored to a common left edge.

0.1.12 aligns teaching skill names along a shared left edge, instead of
aligning their endings. Each skill remains on its own line with its learned tag.

0.1.11 displays each teaching skill on its own aligned row, with the label
only on the first row. Learned tags remain beside their corresponding skills.

0.1.8 adds a small green **(learned)** tag next to teaching skill ranks your
hunter has learned. This works in both compact and expanded tooltips.
The tag is saved per character in `HunterLensCharDB`; learning a higher rank
does not imply that lower ranks were learned separately.

After installing, open **Beast Training** to sync existing learned ranks.
Enable its Available, Unavailable and Already Known filters to include all
visible entries. The addon reads the current list without changing filters.
Each pet family can show a different subset; open training with your other
families to fill in more ranks. New learning system messages also update tags.
Simply taming a pet or seeing a skill in its spellbook does not mark the
skill learned: the hunter must learn it by using the pet. Untagged skills can
still be learned already if the relevant list/message has not been read yet.

0.1.7 adds 20 reviewed creature teaching records from Wowhead's live Forever
catalog, including Wildplains Patriarch's Cower 4 and 1.30-second speed.
It includes five additional known tamed speeds and confirms 15 more tames.
The compact tooltip and personal-recording behavior are unchanged.

0.1.6 shares saved Beast Lore tameability across all levels of the same NPC
in the same map. Older per-level records are reused when they agree; conflicting
older records need a fresh Beast Lore check. Different creature IDs and maps
remain separate, and above-your-level taming restrictions still apply.

HunterLens remembers native Beast Lore tameability per NPC and map,
including "Cannot Be Tamed". It uses that result on future hovers, avoids
duplicating a visible native status line, and hides tamed-speed rows for
untameable creatures. Current native evidence and your successful tames take
priority over a saved Beast Lore result.

0.1.4 fixes recorder startup on Forever by removing the unsupported legacy
`CRAFT_SHOW` event. Beast Training detection continues through `TRAINER_SHOW`.

A small, standalone **World of Warcraft: Forever** addon that adds hunter pet
information to beast hover tooltips. Targets **Interface 16001 / Forever 1.60.1**.
Enabled for hunters by default. No other addon or library is required.

## Install

Extract `HunterLens.zip` into your WoW installation's
`_forever_/Interface/AddOns/` folder. The resulting path must be
`AddOns/HunterLens/HunterLens.toc`. Enable HunterLens in the AddOns list and
hover a beast. If you copied it while logged in, restart WoW so it discovers
the new addon. For later file updates, `/reload` is sufficient.

## Tooltip information

The default view is compact: family and tameability share one line, followed
by one attack-speed row and individually aligned rows of known teaching skills.
It omits the addon heading, empty rows, missing-skill and missing-speed messages,
and routine taming reminders. Wild speed is labelled **wild** when no tamed
speed is known. Unconfirmed information remains explicitly labelled.

Hold **Shift before hovering** for the full information described below,
including missing-data messages, evidence, both speeds, NPC ID and source date.
Use `/hl details` to keep that expanded view enabled.

- **Tameable**: Yes when a successful Forever tame is recorded; No when the
  creature is reported untameable or currently has an owner. A native Beast Lore
  tameability line takes priority over the bundled data. Creatures merely listed
  in the catalogue say **Listed; not yet confirmed**. Missing entries say Unknown.
- **Tame now**: warns about creatures above your current level or dead creatures.
  Even a tameable creature still requires Tame Beast and an available pet slot.
- **Attack speed (wild)**: the creature's current seconds per swing, read from
  the game. This can include temporary effects and can be unavailable in combat.
- **Attack speed (tamed)**: a recorded post-tame speed or documented innate
  speed trait, independent of the live wild speed. Missing data stays Unknown.
  This represents the recorded speed, before your own pet's temporary effects.
- **Skills from taming**: creature-specific skill names and ranks, including
  Forever family abilities. These are skills the tamed beast comes with, which
  you learn by using it; taming alone does not immediately teach your hunter
  every listed rank. Innate speed traits are separate from learnable skills.
  Ranks requiring a higher level than the hovered creature are omitted.

Unconfirmed community reports are explicitly marked. An empty skill list means
**Unknown**, never "teaches nothing". A pet family's ability list is not used as
proof that an individual beast teaches every ability in that family.

## Personal tame recording

From 0.1.3 onward, a successful Tame Beast channel followed by a matching new pet
records tameability, its first readable skill list, and measured pet speed.
The next hover over that kind of wild creature shows **Tameable**. Records are
saved account-wide in `HunterLensDB` and survive `/reload` and addon updates.
Native Beast Lore and current ownership still take precedence.

Skill and speed observations apply to the exact level tamed. Measured speeds
are labelled **observed pet**, because talents or buffs may affect them; they
do not replace a bundled baseline tamed speed. Only recognized tame-learned
skills appear under Teaches; trainer skills and pet commands are excluded.
Unreadable or empty spellbooks remain unknown. Training a pet later does not
change its recorded starting skills. No observations are transmitted.

Failed or interrupted attempts do not confirm a tame. A pet must appear within
10 seconds after the channel ends and match the target's family and level.
The target's original NPC ID is captured at channel start, since Forever pet
GUIDs can identify a generic hunter pet rather than its wild origin.

Earlier tames cannot be reconstructed reliably from an existing pet. Reload
after installing 0.1.3, then tame a creature again to begin recording it.

## Commands

| Command | Action |
| --- | --- |
| `/hl on` / `/hl off` | Enable or disable tooltip additions |
| `/hl all` / `/hl hunters` | Show for all classes or hunters only |
| `/hl details` | Toggle the full expanded tooltip |
| `/hl sources` | Show data credits and source links |
| `/hl debug` | Show the last tooltip error, if any |
| `/hunterlens` | Alias for `/hl` |

Move the pointer away and hover again after changing a setting. Options are
saved account-wide in `HunterLensDB`; replacing the addon folder preserves them.

## Coverage and limitations

The December 14, 2026 snapshot covers **803 creatures**, including **473 with
recorded skills**, **452 with a recorded tamed speed or speed trait**, and
**542 with a recorded successful tame**. Version 0.1.1 adds Juvenile Vuldren's Bite Rank 1, cross-checked
on the Forever pages of Petopia and Wowhead. This is community observation data, not a complete or
Blizzard-verified bestiary. Missing information, changed spawns, and differences
between levels of the same NPC can still occur. See `SOURCES.md`.

The addon does not connect to websites in game. New shared data requires a new
addon build. Native Beast Lore tameability is saved across sessions for the
same NPC and map, regardless of level. Creature names in the catalogue are English;
live family and spell names use the client language where available. Labels
are English. It does not add windows, map markers, pet training automation or
combat actions.

Offline checks execute the actual shipped Lua under Lua 5.1 and cover modern
and legacy tooltip hooks, native Beast Lore overrides, level gating, missing
and uncertain data, protected values, duplicate hovers, owned beasts, class
filters, saved settings, and snapshot integrity. **In-game verification remains
necessary**, including tooltip layout and combat API restrictions.

Before release, hover a known skill teacher and an unknown beast; use Beast
Lore; check a higher-level beast, a dead beast and another hunter's pet; enter
combat; hover repeatedly; change `/hl` options and `/reload`. Confirm that
tooltips stay readable and `/hl debug` reports no errors.

## Credits and license

Pet data derived from **TrueshotLodge**, Copyright (c) 2026 chazlander, and
**Forever Hunter Pets**, Copyright (c) 2026 Elmar Höfinghoff, both MIT-licensed.
Their license notices are included. See `SOURCES.md` for links and exact inputs.
HunterLens code is GPL-3.0-or-later; see `LICENSE`. Game names and content belong
to Blizzard Entertainment. This addon is not affiliated with Blizzard.
