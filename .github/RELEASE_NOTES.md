# HunterLens 0.1.22

Refreshes teaching observations for 13 creatures and adds three
map-specific tame exclusions from Forever Hunter Pets 1.7.0. The
snapshot covers 802 creatures. The reviewed Blind Screecher rank
exclusion remains in place.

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
