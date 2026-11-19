# HunterLens

- Target WoW Forever. Keep feature Lua in `HunterLens/` and the data builder, input metadata, and review inputs in `tools/`. Refresh generated `Data.lua` using the documented builder and check that the package retains both upstream licenses and the manifest.
- Use the add-on namespace for private code. Initialize the account and per-character SavedVariables for this add-on on its `ADDON_LOADED`. Preserve their existing names and scope.
- Run `python tests/test_addon.py`, `python tests/test_package.py`, and `python tools/package.py`. For a release candidate pass `--tag vX.Y.Z` with the TOC version. Record a client smoke test for changes to tooltip hooks or pet events.
