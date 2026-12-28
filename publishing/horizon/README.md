MineLights is a Minecraft Fabric, Quilt, Forge, NeoForge and [Horizon](https://playhorizon.dev/mods/minelights) mod that brings your world to life with dynamic RGB lighting effects for your peripherals. It targets Minecraft versions from 1.14.3 onward on Fabric, 1.14.4 onward on Quilt, Forge releases from 1.7.2 onward, NeoForge releases from 1.20.2 onward and Horizon releases from 26.3 onward.

Supported versions: Horizon `26.3 - 26.4.1` (latest `2.4.2-26.4.1` targets Minecraft `26.4.1` on Horizon commit `ee172b7b26ebc080a62d0914363e5e3c4de68c84`; older `26.3` is covered by `2.4.1`). Horizon Launcher compiles it for the pinned build. Native code runs with your account permissions and requires enabling native-code trust in the launcher.

*Also available for Java Minecraft (Fabric, Quilt, Forge, and NeoForge) on [Modrinth](https://modrinth.com/mod/minelights).*

## Features

- **Multi-SDK RGB Support**: Connects directly to **OpenRGB** and **Yeelight**, and supports Corsair iCUE, Logitech G HUB, Razer Chroma, MSI Mystic Light, ASUS Aura Sync, SteelSeries GameSense, Wooting, Novation, and Raspberry Pi Pico through [MineLights Server](https://github.com/megabytesme/MineLights-Server).
- **Dynamic Environmental Effects**:
  - **Biome Colours**: Smooth transitions matching your current biome (including Ice Caves).
  - **Weather Effects**: Rain and lightning flashes during thunderstorms.
  - **Status Effects**: Your lighting reacts when you are on fire, poisoned, withering or frozen.
  - **Block Effects**: Unique themes for lava, fire, and portals.
- **In-Game Status Bars**: Display health, absorption, hunger, saturation, air, and experience on chosen keyboard keys, plus the locator bar for players and waypoints.
- **Compass**: Shows a compass on your numpad (extended keyboards) when carrying a compass, lodestone compass, or recovery compass: or toggle it always on pointing to world spawn, `0, 0`, or player spawn.
- **Configurable**: Adjust keys, colours, integrations, and individual devices from Horizon's Mods menu or `/minelights`.
- **Multiple Languages**: English (UK, US, Australia, Canada, New Zealand), Anglish, Basque, Catalan, Chinese (Simplified), Dutch, French (France, Canada), Frisian, Galician, German, Hindi, Indonesian, Italian, Japanese, Kannada, LOLCAT, Luxembourgish, Malay, Pirate Speak, Polish, Portuguese (Brazil), Russian, Scottish Gaelic, Shakespearean English, Spanish (Spain, Mexico), Swedish, Tamil, Tatar, Turkish, Upside Down English, Vietnamese, and Welsh.

## Supported RGB Software

- **OpenRGB**: Full device support (`DIRECT` mode). Requires OpenRGB (Windows, Linux, and macOS).
- **MineLights Server** (Windows only): Supports additional RGB APIs via [MineLights Server](https://github.com/megabytesme/MineLights-Server):
  - **Corsair iCUE**: Full device support for keyboards, mice, headsets, and more via the iCUE SDK (requires Corsair iCUE).
  - **Logitech G HUB / Lightsync**: Controls Logitech G keyboards, mice, headsets, and other Lightsync-enabled gear (requires Logitech G HUB).
  - **Razer Chroma**: Extensive support for Razer Chroma-enabled peripherals like keyboards, mice, and mousepads (requires Razer Synapse).
  - **MSI Mystic Light**: Control for motherboards, GPUs, and other devices via the Mystic Light SDK (requires MSI Center).
  - **ASUS Aura Sync**: Control for motherboards, GPUs, and other devices via the ASUS Aura SDK (requires Armoury Crate).
  - **SteelSeries GameSense**: Integration with SteelSeries peripherals like keyboards, mice, and headsets (requires SteelSeries GG).
  - **Wooting**: Direct, low-latency control for Wooting analog keyboards (requires Wootility).
  - **Novation**: Support for Novation MIDI controllers like the Launchpad, enabling unique grid-based effects.
  - **Raspberry Pi Pico**: Directly control custom DIY lighting projects powered by a Raspberry Pi Pico.
- **Yeelight**: Directly control your Yeelight smart bulbs (Universal).

## First Start

### 1. Before Launching

- **Native-code trust**: In Horizon Launcher, allow **native-code trust** when prompted so Horizon can compile MineLights for the pinned build (`ee172b7`).
- **OpenRGB users**: Open OpenRGB, go to the **SDK Server** tab, and click **Start Server** (`127.0.0.1:6742` by default). Keep OpenRGB running while Horizon is open.
- **Other RGB software (Windows)**: Make sure your hardware's companion app (iCUE, G HUB, Synapse, MSI Center, Armoury Crate, SteelSeries GG, or Wootility) is running.

### 2. On the Title Screen

- When Horizon finishes loading, connected devices (such as OpenRGB with its SDK Server running) turn **Mojang red** to confirm MineLights is active.
- **MineLights Server (Windows, optional)**: Downloading and launching the reviewed MineLights Server `2.4.1` stays **off until you confirm it**. To enable it immediately, run:
  ```text
  /minelights confirm server-autostart
  ```
  On entering a world, MineLights also checks GitHub release metadata for newer server versions by default (notice only; turn off **Check for MineLights Server updates** in settings or with `/minelights set check-server-updates off` to disable it).

### 3. Enable Your Integrations & Devices

1. Open **Mods > MineLights** in Horizon.
2. Enable the integrations you want to use (OpenRGB, Corsair iCUE, Yeelight, etc.).
3. Save and click **Refresh Devices** so MineLights detects your hardware.
4. Re-open the settings if you want to disable any specific devices.

### 4. Enter a World

- Load into a singleplayer world or multiplayer server. Your lighting switches from title-screen red to live biome, weather, status-bar, compass, and effect lighting.

## Usage

- **Mods Menu**: Open **Mods > MineLights** anytime to toggle integrations, disable specific devices, or turn off **Check for MineLights Server updates**.
- **Commands (`/minelights`)**:

```text
/minelights
├── help
├── list
├── get <setting|all>
├── set <setting> <value>
├── toggle <setting>
├── confirm
│   └── server-autostart
├── devices [clear]
├── device <number> <on|off>
├── refresh
├── check-update
├── server
│   ├── status
│   ├── list
│   ├── import <path>
│   ├── remove <server-id>
│   ├── stop [server-id]
│   └── check-update
└── openrgb
    ├── list
    ├── add <host> <port>
    └── remove <number>
```

- **Examples**:
  - `/minelights set health-bar-keys F1,F2,F3,F4` (comma-separated key names)
  - `/minelights set health-color #FF0000` (hex `#RRGGBB`)
  - `/minelights set led-overrides Keyboard|1=F1` (separate multiple with `;`; `none` to clear)
  - `/minelights set outside-world-profile <profile name>` (restoring OpenRGB lighting outside worlds is **off by default**; skipped if the server has disabled devices)
- MSI Mystic Light requires restarting MineLights Server as administrator (from its system tray menu).

## OpenRGB Setup (Optional)

1. Install the latest OpenRGB and restart your computer after installing or updating.
2. Start OpenRGB, open the **SDK Server** tab, and click **Start Server**.
3. Keep OpenRGB running while Horizon is open. MineLights connects to `127.0.0.1:6742` by default.

## Links & Support

- **Source & Issues**: [github.com/megabytesme/MineLights](https://github.com/megabytesme/MineLights)
- **MineLights Server**: [github.com/megabytesme/MineLights-Server](https://github.com/megabytesme/MineLights-Server)
- **Java Edition (Fabric, Quilt, Forge, NeoForge)**: [modrinth.com/mod/minelights](https://modrinth.com/mod/minelights)
