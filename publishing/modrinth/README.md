# MineLights

![MineLights demo on an Asus laptop](https://github.com/user-attachments/assets/fd0adbbf-eaf4-46c1-bcfc-e56b5df13e32)

*MineLights running on an Asus laptop. Video courtesy of Nukepatrol99.*

MineLights is a Minecraft Fabric, Quilt, Forge, NeoForge and [Horizon](https://playhorizon.dev/mods/minelights) mod that brings your world to life with dynamic RGB lighting effects for your peripherals. It targets Minecraft versions from 1.14.3 onward on Fabric, 1.14.4 onward on Quilt, Forge releases from 1.7.2 onward, NeoForge releases from 1.20.2 onward and Horizon releases from 26.3 onward.

> **Supported versions:** Minecraft `1.14.3 - 26.4.1` (Fabric), `1.14.4 - 26.4.1` (Quilt), `1.7.2 - 26.4.1` (Forge), `1.20.2 - 26.4.1` (NeoForge), and Horizon `26.3 - 26.4.1`.
>
> **Also available for Horizon:** Get the Horizon version on [playhorizon.dev/mods/minelights](https://playhorizon.dev/mods/minelights).

## Features

- **Extensive Multi-SDK Support**: Integrates with multiple RGB ecosystems simultaneously: OpenRGB, Corsair iCUE, Logitech G HUB, Razer Chroma, MSI Mystic Light, ASUS Aura, SteelSeries GameSense, Wooting, Novation, Raspberry Pi Pico, and Yeelight.
- **Dynamic Environmental Effects**: Real-time lighting that reacts to your surroundings:
  - **Biome Colours**: Smooth transitions to match your current biome.
  - **Weather Effects**: Rain and dramatic lightning flashes during thunderstorms.
  - **Status Effects**: Your lighting reacts when you are on fire, poisoned, withering or frozen.
  - **Block Effects**: Standing in lava, fire, or portals triggers unique lighting themes.
- **In-Game Status Bars**: Show health, absorption, hunger, saturation, air, and experience on your chosen keyboard keys. On Minecraft `1.21.6+`, a locator bar can also track players and waypoints.
- **Compass**: A compass on your numpad (extended keyboards only) appears when you carry a compass, lodestone compass, or recovery compass: or keep it always visible pointing to world spawn, `0, 0`, or your player spawn.
- **Highly Configurable**: Customise keys, colours, integrations, and individual devices in-game or via `/minelights` commands.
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

- **OpenRGB users**: Open OpenRGB, go to the **SDK Server** tab, and click **Start Server** (`127.0.0.1:6742` by default). Keep OpenRGB running while Minecraft is open.
- **Other RGB software (Windows)**: Make sure your hardware's companion app (iCUE, G HUB, Synapse, MSI Center, Armoury Crate, SteelSeries GG, or Wootility) is running.

### 2. On the Title Screen

- When Minecraft finishes loading, connected devices (such as OpenRGB with its SDK Server running) turn **Mojang red** to confirm MineLights is active.
- **MineLights Server (Windows)**: On first run, MineLights automatically downloads [MineLights Server](https://github.com/megabytesme/MineLights-Server) when needed and checks for updates by default. If a download completes, you will see a chat notice letting you know a restart is required.

### 3. Enable Your Integrations & Devices

1. Open **Mods > MineLights > Config** (the gear icon).
2. Enable the integrations you want to use (OpenRGB, Corsair iCUE, Yeelight, etc.).
3. Click **Save**, then run **Refresh Devices** so MineLights detects your hardware.
4. Re-open the config if you want to disable any specific devices.

### 4. Enter a World

- Load into a singleplayer world or multiplayer server. Your lighting switches from title-screen red to live biome, weather, status-bar, compass, and effect lighting.

## Usage

- **In-game Config**: Re-enter **Mods > MineLights > Config** anytime to toggle integrations, disable specific devices, or change effect keys and colours.
- **Commands (`/minelights`)**:

```text
/minelights
├── help
├── list
├── get <setting>
├── set <setting> <value>
├── toggle <boolean-setting>
├── devices [clear]
├── device <number-or-id> <on|off>
├── refresh
├── server
│   ├── list
│   ├── pair-import <file>
│   ├── remove <id>
│   ├── stop [server-id]
│   └── check-update
└── openrgb
    ├── list
    ├── add <host> [port]
    └── remove <host> [port]
```

- **Examples**:
  - `/minelights set health-bar-keys F1,F2,F3,F4` (comma-separated key names)
  - `/minelights set health-color #FF0000` (hex `#RRGGBB`)
  - `/minelights set led-overrides Keyboard|1=F1` (separate multiple with `;`; `none` clears; LED indexes appear in the game log)
  - `/minelights set outside-world-profile <profile name>` (restoring OpenRGB lighting outside worlds is **off by default**; skipped if the server has disabled devices)
- ⚠️ **MSI Mystic Light** requires restarting MineLights Server as administrator (from its system tray menu).

## Prerequisites

- **Mod loader**: Matching **Fabric**, **Quilt**, **Forge**, or **NeoForge** installation.
- **Mod Menu & Cloth Config API**: Required to access the in-game configuration screen (where available for your version).
- **No Quilt API bundle required**: MineLights runs on Quilt without QSL, QFAPI, or Fabric API.
- **(Optional) OpenRGB** or your hardware's official RGB software.

## Installation

Place the downloaded MineLights JAR into your `mods` folder and start Minecraft.

- **Manual MineLights Server setup (Windows)**: To install it yourself, enable **Manage MineLights Server manually** in MineLights' server settings (disables automatic downloads and replacements). With **Check for MineLights Server updates** enabled, chat notices still alert you to new versions. Place `MineLights.exe` in `mods/MineLights/` (Fabric, Forge, NeoForge) or `MineLights/` (Quilt).
- **Older releases**: For **v2.2**, place the mod in your `mods` folder and follow the on-screen instructions. For **v2.1 or below**, follow the guide in that release's changelog.

### OpenRGB Setup (Optional)

1. Install the latest OpenRGB version and restart your computer after installing or updating.
2. Open OpenRGB, go to the **SDK Server** tab, and click **Start Server**.
3. Keep OpenRGB running while playing. MineLights connects to `127.0.0.1:6742` by default.

## Links & Contact

- **Source & Issues**: [github.com/megabytesme/MineLights](https://github.com/megabytesme/MineLights)
- **MineLights Server**: [github.com/megabytesme/MineLights-Server](https://github.com/megabytesme/MineLights-Server)
- **Horizon version**: [playhorizon.dev/mods/minelights](https://playhorizon.dev/mods/minelights)
