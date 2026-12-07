# HunterLens 0.1.21

Refreshes tame, skill and attack speed observations from TrueshotLodge and
Forever Hunter Pets 1.6.0. The snapshot contains 802 creatures, including
535 recorded tames, 472 with known skills and 446 with speed data. Blind
Screecher's disputed Sonic Blast rank remains excluded.

Compact beast tooltips for World of Warcraft: Forever 1.60.1 (Interface 16001).

- Tameability, pet family, attack speed and the skill ranks a creature teaches.
- Green (learned) tags saved per hunter; sync existing ranks through Beast Training.
- Local recording of successful tames and saved Beast Lore tameability.
- Compact default layout; hold Shift before hovering for details.
- Includes reviewed Forever pet data and credits; missing information remains unknown.

Extract HunterLens.zip into `_forever_/Interface/AddOns/`. The resulting path
must be `AddOns/HunterLens/HunterLens.toc`. No dependencies are required.

Open Beast Training with all filters enabled to sync learned ranks. Each pet
family may show a different subset. New learning messages update tags as you play.

Validated with offline Lua 5.1 behavior checks and package checks. In-game
verification remains necessary; this release is a test build.
