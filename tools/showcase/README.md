# MineLights Virtual RGB Showcase Toolkit

Reusable, deterministic capture and rendering toolkit for producing clean MineLights screenshots, animated WebPs, GIFs, and MP4s without photographing physical hardware.

Run on a PC with **no physical OpenRGB server running** on the target port (or pass a custom `--port` such as `16742`).

## Files

- `keyboard_layout.py` - Standard 104-key ANSI keyboard geometry and OpenRGB LED names (`Key: ...`), extended mousemat (16 perimeter LEDs), mouse (4 zones), and case fan (8 hub LEDs).
- `fake_openrgb_server.py` - Virtual OpenRGB SDK server (protocol v0-v4) that advertises the 4 virtual devices and logs every LED update as timestamped JSONL (`rgb_frames.jsonl`).
- `capture_scenarios.py` - Launches Horizon via `horizon-launcher mcp`, sets up themed real-biome MineLights scenarios (biomes, rain, thunderstorm and lightning, day/night dimming, Nether portal, on fire, poison, wither, freezing, status bars and compass), and captures synced game frames + OpenRGB logs.
- `render_showcase.py` - Composites each synced game frame and per-LED RGB state onto either a **desktop** layout (monitor, full-tower PC case with animated RGB fan, mechanical keyboard, extended RGB mousemat, and gaming mouse) or a **laptop** layout (3:2 laptop with compact RGB keyboard, trackpad, mousemat, and mouse), exporting 4K PNG/JPEG (`<= 1 MiB`), animated WebP (`<= 4.8 MiB` by default), GIF, or MP4.

## Requirements

- Python 3.10+
- `Pillow` (`pip install pillow`)
- Optional: `ffmpeg` on `PATH` for MP4 output

## Quick Start

```powershell
# 1. Capture synced scenarios (Horizon)
python tools/showcase/capture_scenarios.py `
  --launcher "<path-to-horizon-launcher>" `
  --version "<native-version-id>" `
  --port 16742 `
  --out recordings

# 2. Render an animated WebP (auto-fitted under 4.8 MiB) for desktop or laptop
python tools/showcase/render_showcase.py animate `
  --scenario recordings/07-weather-thunderstorm `
  --layout desktop `
  --out showcase/desktop/thunderstorm.webp

# 3. Render a 4K Horizon-compliant JPEG still (<= 1 MiB)
python tools/showcase/render_showcase.py still `
  --game recordings/02-biome-plains/frame-0040.png `
  --rgb recordings/02-biome-plains/rgb_frames.jsonl `
  --layout desktop `
  --label "Plains Biome" `
  --out showcase/desktop/plains.jpg
```

## Java Capture

For Fabric, Quilt, Forge, or NeoForge, run `fake_openrgb_server.py --port 6742 --out recordings/rgb_frames.jsonl` directly while playing Minecraft (with OpenRGB enabled in MineLights), then pass your screenshots + `rgb_frames.jsonl` to `render_showcase.py`.
