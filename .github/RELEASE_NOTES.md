# HunterLens 0.1.23

Refreshes TrueshotLodge data for 11 existing creatures and updates
the catalogue to 803 entries. Adds Ravasaur Matriarch and Shimmering
Lurker and follows the upstream catalogue removal of Enraged Panther.
The curated skill reviews and map-specific exclusions remain included.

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
