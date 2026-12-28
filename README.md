# MineLights

| Download | Icon | Preview |
|----------|------|---------|
| <a href="https://modrinth.com/mod/minelights" aria-label="MineLights on Modrinth"> <picture> <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/gabrielvicenteYT/modrinth-icons/refs/heads/main/Branding/Badge/badge-dark.svg"> <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/gabrielvicenteYT/modrinth-icons/refs/heads/main/Branding/Badge/badge-light.svg"> <img alt="MineLights on Modrinth" src="https://raw.githubusercontent.com/gabrielvicenteYT/modrinth-icons/refs/heads/main/Branding/Badge/badge-dark.svg"> </picture> </a><br><br><a href="https://playhorizon.dev/mods/minelights" aria-label="MineLights on Horizon"><img alt="Download for Horizon" src="https://img.shields.io/badge/Horizon-playhorizon.dev-6D28D9?style=for-the-badge"></a> | <img src="https://github.com/user-attachments/assets/c0d50adb-0242-4603-89a5-074b40903606" alt="MineLights Icon" height="200"> | ![output](https://github.com/user-attachments/assets/fd0adbbf-eaf4-46c1-bcfc-e56b5df13e32) |
| Download from Modrinth (Java) or Horizon | Made by me! (I love MS Paint) | <small><em>MineLights running on an Asus laptop. Video courtesy of Nukepatrol99.</em></small> |

MineLights is a Minecraft Fabric, Quilt, Forge, NeoForge and [Horizon](https://playhorizon.dev/mods/minelights) mod that brings your world to life with dynamic RGB lighting effects for your peripherals. It targets Minecraft versions from 1.14.3 onward on Fabric, 1.14.4 onward on Quilt, Forge releases from 1.7.2 onward, NeoForge releases from 1.20.2 onward and Horizon releases from 26.3 onward.

###### Currently supported: Minecraft 1.14.3 - 26.4.1 (Fabric), 1.14.4 - 26.4.1 (Quilt), 1.7.2 - 26.4.1 (Forge), 1.20.2 - 26.4.1 (NeoForge), and Horizon 26.3 - 26.4.1

## Features

- **Extensive Multi-SDK Support**: Integrates with a wide array of RGB SDKs simultaneously, including OpenRGB, Corsair iCUE, Logitech G HUB, Razer Chroma, MSI Mystic Light, ASUS Aura, SteelSeries GameSense, Wooting, Novation, Raspberry Pi Pico, and Yeelight.
- **Dynamic Environmental Effects**: Your lighting changes in real-time based on your in-game surroundings.
  - **Biome Colours**: Your keyboard's background colour smoothly transitions to match the biome you're in.
  - **Weather Effects**: Experience rain and dramatic lightning flashes during in-game thunderstorms.
  - **Status Effects**: Your lighting reacts when you are on fire, poisoned, withering or frozen.
  - **Block Effects**: Standing in lava, fire, or portals will trigger unique lighting themes.
- **In-Game Status Bars**: Show health, absorption, hunger, saturation, air, and experience on your chosen keyboard keys. On Minecraft 1.21.6 and later, a locator bar can also track players and waypoints.
- **Compass**: A compass on your numpad (extended keyboards only) appears when you have a compass, lodestone compass, or recovery compass in your inventory. Alternatively, it can always be displayed via a toggle in settings, pointing to world spawn, `0, 0`, or your player spawn.
- **Highly Configurable**: Change effect keys and colours, integrations, and individual devices through the settings screen and `/minelights` commands.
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

- **OpenRGB users**: Open OpenRGB, go to the **SDK Server** tab, and click **Start Server** (`127.0.0.1:6742` by default). Keep OpenRGB running while you play.
- **Other RGB software (Windows)**: Make sure your hardware's companion app (iCUE, G HUB, Synapse, MSI Center, Armoury Crate, SteelSeries GG, or Wootility) is running.
- **Horizon users**: In Horizon Launcher, allow **native-code trust** when prompted so MineLights can compile for the pinned Horizon build (`ee172b7`).

### 2. On the Title Screen

- When the game finishes loading, compatible connected devices (such as OpenRGB with its SDK Server running) turn **Mojang red** to confirm MineLights is active.
- **Windows: MineLights Server**:
  - On **Java (Fabric, Quilt, Forge, NeoForge)**, MineLights downloads [MineLights Server](https://github.com/megabytesme/MineLights-Server) automatically when needed and checks for updates by default. If a download completes, follow the chat notice to restart the game.
  - On **Horizon**, downloading and launching the reviewed MineLights Server stays **off until you confirm it** (run `/minelights confirm server-autostart` to enable it). Entering a world still checks GitHub release metadata for newer server versions by default (notice only; can be turned off in settings).

### 3. Enable Your Integrations & Devices

1. Open **Mods > MineLights > Config** (the gear icon).
2. Enable the integrations you want to use (OpenRGB, Corsair iCUE, Yeelight, etc.).
3. Click **Save**, then run **Refresh Devices** so MineLights detects your hardware.
4. Re-open the config if you want to disable any specific devices.

### 4. Enter a World

- Load into a singleplayer world or multiplayer server. Your lighting switches from title-screen red to live biome, weather, status-bar, compass, and effect lighting.

## Usage

- **Settings Screen**: Re-open **Mods > MineLights > Config** anytime to toggle integrations, disable individual devices, and adjust effect keys or colours.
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
  - `/minelights set led-overrides Keyboard|1=F1` (separate multiple with `;`; `none` to clear; LED indexes appear in the game log)
  - `/minelights set outside-world-profile <profile name>` (restoring OpenRGB lighting outside worlds is **off by default**, and is skipped when that server contains disabled devices)
- ⚠️ **MSI Mystic Light** requires restarting MineLights Server as administrator (from its system tray menu).

## 🛠️ Installation

### Java (Fabric, Quilt, Forge, NeoForge)

- **Prerequisites**:
  - Install the matching loader (**Fabric**, **Quilt**, **Forge**, or **NeoForge**).
  - **Mod Menu** and **Cloth Config API**: Required to access the in-game configuration screen (where available for your loader/version).
  - **No Quilt API bundle required**: MineLights runs on Quilt without QSL, QFAPI, or Fabric API.
  - **(Optional)** Install OpenRGB and/or your hardware's official RGB software.
- **Install**: Download from [Modrinth](https://modrinth.com/mod/minelights) and place the JAR in your `mods` folder. To manage MineLights Server manually instead of downloading automatically, enable **Manage MineLights Server manually** in MineLights' server settings and place `MineLights.exe` in `mods/MineLights` (Fabric, Forge, NeoForge) or `MineLights` (Quilt).
- **Older versions**: For v2.2, place the mod in your `mods` folder and follow the on-screen instructions. For v2.1 or below, follow the guide in that release's changelog.

### Horizon

- Install **MineLights** directly from the Horizon Launcher or **[playhorizon.dev/mods/minelights](https://playhorizon.dev/mods/minelights)**.
- Version `2.4.2-26.4.1` targets Minecraft `26.4.1` on Horizon commit `ee172b7b26ebc080a62d0914363e5e3c4de68c84` (older `26.3` is supported by `2.4.1`). Because it is a native source package, Horizon Launcher compiles it for that pinned build and requires enabling native-code trust.
- MineLights Server uses authenticated V2 and pinned TLS for remote pairing.

### OpenRGB Setup (Optional)

1. Install the latest OpenRGB version and restart your computer after installing or updating.
2. Start OpenRGB, open the **SDK Server** tab, and click **Start Server**.
3. Keep OpenRGB running while the game is open. MineLights connects to `127.0.0.1:6742` by default.

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, testing, and pull request guidance.

## Contact

For any questions, suggestions, or bug reports, please [open an issue](https://github.com/megabytesme/MineLights/issues) on GitHub.
