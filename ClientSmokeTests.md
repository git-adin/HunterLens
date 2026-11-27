# Forever client smoke checks

## 0.1.16 — restore original separate rows (2026-11-23)

Status: restores the native row layout shown in the user's 0.1.11 screenshot;
confirmation after reinstall is pending. All custom skill frames, native font
position changes and periodic alignment code are removed.

After `/reload`, hover Longtooth Runner. Confirm one skill per row with names
right-aligned and learned tags beside them, with Teaches shown once. Check
Shift-hover, a one-skill beast and an item, and confirm no bouncing or overlap.

## 0.1.15 — inserted skill frame (2026-11-23)

Status: pending in-client verification. Uses the supported
`GameTooltip_InsertFrame` API with addon-owned font strings, reserved height
and a single left-aligned skill column. There is no OnUpdate layout hook,
native text anchor modification, or periodic repositioning. Clients lacking
the inserted-frame API fall back to stable native rows.

After `/reload`, hover Longtooth Runner for several seconds and confirm no
bouncing, overlap or bottom overflow; skill names should share a left edge.
Check Shift-hover, a single-skill beast, a beast with no recorded skills, and
an item. Confirm the inserted frame hides when the tooltip clears or hides.

## 0.1.14 — one column reference (2026-11-23)

Status: failed in the client. The user reported bouncing text; the repeated
alignment check was competing with native tooltip layout.

Check that Bite, Dash and Furious Howl start at the same horizontal position
and remain aligned while hovering. Verify single-skill, Shift-hover and item
tooltips, and that Attack remains on its own row.

## 0.1.13 — separate rows with shared left anchor (2026-11-23)

Status: user screenshot confirms separate rows without overlap, but the first
skill remains farther right than continuation skills. This prompted 0.1.14.

After `/reload`, check Longtooth Runner: Attack stays on its own row; Bite,
Dash and Furious Howl have matching left edges with no overlap or overflow.
Check Shift-hover, then another beast and an item for restored normal layout.

## 0.1.12 — shared left edge (2026-11-23)

Status: failed in the user's client screenshot. The multiline right-hand
cell did not reserve enough height and overlapped Attack and the bottom border.

After `/reload`, hover Longtooth Runner. Confirm Bite, Dash and Furious Howl
begin at the same horizontal position, with each learned tag on its own skill
line and Teaches appearing once. Check Shift-hover too. Then hover a different
beast and an item to confirm their normal right-hand values still align normally.

## 0.1.11 — aligned skill rows (2026-11-23)

Status: verified by the user's subsequent screenshot: skills display on
separate rows. The screenshot also showed their names were right-aligned,
which prompted the 0.1.12 shared-left-edge adjustment.

After installing, `/reload` and hover Longtooth Runner (or another beast with
several recorded skills). Confirm each skill occupies a separate row in the
right-hand tooltip column, Teaches appears once, learned tags stay beside the
correct skill, and the tooltip is narrower than the former comma-separated
layout. Hold Shift before hovering and confirm the expanded skill rows align
in the same column. Check one beast with one skill and one with unknown skills.
