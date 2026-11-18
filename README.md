# HunterLens

Standalone beast tooltips for WoW Forever. Install instructions, features,
data coverage and limitations: [addon README](HunterLens/README.md).

**[Download HunterLens.zip](https://github.com/git-adin/HunterLens/releases/latest/download/HunterLens.zip)**
· [All releases](https://github.com/git-adin/HunterLens/releases)

Adds tameability, attack speed and skill ranks to beast tooltips in a compact
layout, with green **(learned)** tags for ranks your hunter knows. Records your
successful tames and Beast Lore results. Built for **Forever 1.60.1 / Interface
16001**; no other addons are required.

Extract the release ZIP into `_forever_/Interface/AddOns/`, giving
`AddOns/HunterLens/HunterLens.toc`. Restart WoW for a first install or `/reload`
after updating. Open Beast Training with all filters enabled to sync existing
learned ranks. Hold Shift before hovering for full details. Type `/hl` for help.

Use the release ZIP; GitHub's Code > Download ZIP contains development folders.
Data coverage and in-game behavior still need player verification; offline
tests do not substitute for testing inside WoW.

The installable addon lives in `HunterLens/`. Development tools and tests stay
outside the game folder. This project does not change the other workspace addons.

## Development

Use Python 3 with `lupa` available (the workspace `.tools` folder is supported):

```powershell
python -m pip install --target .tools -r tests/requirements.txt
python tests/test_addon.py
python tests/test_package.py
python tools/package.py
```

To refresh the data, check out the MIT-licensed sources listed in
[SOURCES.md](HunterLens/SOURCES.md), run the generator, then run tests and package:

```powershell
python tools/build_data.py <TrueshotLodge checkout> <Forever-Hunter-Pets checkout> --checked-date YYYY-MM-DD
```

Review source changes and update the check date, source documentation and
coverage counts when refreshing. The generator records exact upstream revisions
and input hashes in `tools/source_manifest.json`. Builds require no network
access once the checkouts exist. No developer dependencies ship in the addon ZIP.

## Releases

Update the TOC version, addon README and `.github/RELEASE_NOTES.md`, then push a
matching version tag, for example `v0.1.8`. GitHub Actions tests the addon and
package, verifies the version, and publishes the installable ZIP plus checksums.
Main-branch pushes and pull requests run the same validation without publishing.

GPL-3.0-or-later; see [LICENSE](LICENSE). Bundled MIT-licensed data retains its
upstream notices; [data sources and credits](HunterLens/SOURCES.md).
