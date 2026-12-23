# MineLights 2.4.2

## Changes

- Added Minecraft 26.4 and 26.4.1 targets for Fabric, Quilt, Forge and NeoForge.
- Added an icy blue biome theme for Ice Caves, including their crevasses.
- On Minecraft 26.4+, health keys turn icy blue during the Freezing effect or when fully frozen.
- Changed **Use Normal Lighting Outside Worlds** (`restoreLightingOutsideWorld`) to default to off, so lighting turns red outside of a world unless enabled.

## Compatibility and fixes

- Hardened waypoint angle calculations and Yeelight reply handling.
- Fixed `/minelights` command suggestions and tab completion on Minecraft 26.4+ and added prefix filtering for setting and value suggestions.
- Fixed localized server notification messages showing raw translation keys on Quilt when running without QSL/QFAPI.
- Fixed Forge 26.4+ Mixin loading and development client launching.
- Fixed Quilt 26.4+ development client launching with Quilt Loader 0.31.0-beta.9.
- Updated 26.4/26.4.1 dependency versions (Fabric API, Quilt Loader, Mod Menu, Cloth Config, Forge and NeoForge).
