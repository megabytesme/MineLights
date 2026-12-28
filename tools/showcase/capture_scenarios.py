#!/usr/bin/env python3
"""Capture clean, themed, real-biome synced Horizon screenshots + virtual OpenRGB frames (v6).

- Locates real `plains`, `swamp`, and `snowy_plains` biomes and waits 1.5s for chunks to load
  after teleporting before building each platform and seating the player back on it
- Resets XP progress points to 0 FIRST so every scene shows the same ~93% full green XP bar
- Rotates the player 360° during `14-hud-bars-compass` so the numpad compass visibly turns
- Disables MineLights chat notices, mob loot, tile drops, and command feedback
- Always teleports back into `minecraft:overworld` and runs Nether Portal & On Fire last
"""

import argparse
import base64
import ctypes
import ctypes.wintypes
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Dict, List, Optional, Tuple

try:
    from PIL import ImageGrab
except ImportError:
    ImageGrab = None


def make_reset(bx: int, by: int, bz: int, dim: str = "minecraft:overworld") -> List[str]:
    return [
        "gamemode creative",
        f"execute in {dim} run tp @s {bx} {by} {bz} 0 0",
        "kill @e[type=!minecraft:player]",
        "clear @s",
        f"execute in {dim} run fill {bx - 8} {by} {bz - 6} {bx + 8} {by + 8} {bz + 12} minecraft:air",
        f"execute in {dim} run fill {bx - 8} {by - 2} {bz - 6} {bx + 8} {by - 2} {bz + 12} minecraft:dirt",
        f"execute in {dim} run fill {bx - 8} {by - 1} {bz - 6} {bx + 8} {by - 1} {bz + 12} minecraft:grass_block",
        # Re-seat player ON TOP of the newly built floor BEFORE switching to survival!
        f"execute in {dim} run tp @s {bx} {by} {bz} 0 0",
        "gamemode survival",
        "effect clear @s",
        "effect give @s minecraft:resistance 9999 4 true",
        "effect give @s minecraft:instant_health 1 10 true",
        "effect give @s minecraft:regeneration 9999 4 true",
        "effect give @s minecraft:saturation 9999 20 true",
        "xp set @s 0 points",
        "xp set @s 29 levels",
        "xp add @s 100 points",
    ]


def make_meadow(bx: int, by: int, bz: int) -> List[str]:
    return [
        f"setblock {bx - 4} {by} {bz + 6} minecraft:poppy",
        f"setblock {bx + 3} {by} {bz + 5} minecraft:dandelion",
        f"setblock {bx - 2} {by} {bz + 8} minecraft:dandelion",
        f"setblock {bx + 5} {by} {bz + 7} minecraft:poppy",
        f"fill {bx - 6} {by} {bz + 9} {bx - 6} {by + 3} {bz + 9} minecraft:oak_log",
        f"fill {bx - 8} {by + 3} {bz + 7} {bx - 4} {by + 4} {bz + 11} minecraft:oak_leaves",
        f"fill {bx - 7} {by + 5} {bz + 8} {bx - 5} {by + 5} {bz + 10} minecraft:oak_leaves",
    ]


def build_scenarios(coords: Dict[str, Tuple[int, int, int]]) -> List[Dict[str, Any]]:
    px, py, pz = coords["plains"]
    sx, sy, sz = coords["swamp"]
    ix, iy, iz = coords["snowy"]
    nx, ny, nz = (0, 100, 0)
    reset_p = make_reset(px, py, pz, "minecraft:overworld")
    meadow_p = make_meadow(px, py, pz)
    reset_s = make_reset(sx, sy, sz, "minecraft:overworld")
    reset_i = make_reset(ix, iy, iz, "minecraft:overworld")
    reset_n = make_reset(nx, ny, nz, "minecraft:the_nether")
    return [
        {
            "id": "02-biome-plains",
            "label": "Plains Biome",
            "tp_first": ("minecraft:overworld", px, py, pz),
            "commands": [*reset_p, *meadow_p, "time set noon", "weather clear", f"tp @s {px} {py} {pz} 0 0"],
            "settle": 2.5,
            "duration_s": 5.0,
        },
        {
            "id": "06-weather-rain",
            "label": "Rain",
            "tp_first": ("minecraft:overworld", px, py, pz),
            "commands": [*reset_p, *meadow_p, "time set noon", "weather rain", f"tp @s {px} {py} {pz} 0 4"],
            "settle": 4.0,
            "duration_s": 6.0,
        },
        {
            "id": "07-weather-thunderstorm",
            "label": "Thunderstorm & Lightning",
            "tp_first": ("minecraft:overworld", px, py, pz),
            "commands": [
                *reset_p, *meadow_p, "time set midnight", "weather thunder",
                f"summon minecraft:armor_stand {px} {py} {pz + 6} {{NoGravity:0b}}",
                f"tp @s {px} {py} {pz} 0 2",
            ],
            "settle": 4.0,
            "timed_commands": [
                (1.2, f"summon minecraft:lightning_bolt {px} {py} {pz + 6}"),
                (3.2, f"summon minecraft:lightning_bolt {px - 2} {py} {pz + 7}"),
                (5.0, f"summon minecraft:lightning_bolt {px + 2} {py} {pz + 6}"),
            ],
            "duration_s": 6.5,
        },
        {
            "id": "08-day-night-cycle",
            "label": "Day / Night Dimming",
            "tp_first": ("minecraft:overworld", px, py, pz),
            "commands": [*reset_p, *meadow_p, "time set 6000", "weather clear", f"tp @s {px} {py} {pz} 0 -5"],
            "settle": 2.0,
            "timed_commands": [
                (round(i * 0.10, 3), f"time set {(6000 + i * 400) % 24000}")
                for i in range(1, 61)
            ],
            "duration_s": 6.2,
        },
        {
            "id": "11-effect-poison",
            "label": "Poisoned",
            "tp_first": ("minecraft:overworld", sx, sy, sz),
            "commands": [
                *reset_s, "time set noon", "weather clear",
                f"fill {sx - 8} {sy - 1} {sz - 6} {sx + 8} {sy - 1} {sz + 12} minecraft:mud",
                f"fill {sx - 5} {sy - 1} {sz + 2} {sx + 5} {sy - 1} {sz + 10} minecraft:water",
                f"fill {sx - 1} {sy - 1} {sz + 3} {sx + 1} {sy - 1} {sz + 5} minecraft:mud",
                f"setblock {sx - 3} {sy} {sz + 4} minecraft:lily_pad",
                f"setblock {sx + 3} {sy} {sz + 4} minecraft:lily_pad",
                f"fill {sx - 2} {sy - 1} {sz + 7} {sx - 2} {sy + 3} {sz + 7} minecraft:oak_log",
                f"fill {sx + 2} {sy - 1} {sz + 7} {sx + 2} {sy + 3} {sz + 7} minecraft:oak_log",
                f"fill {sx - 2} {sy - 1} {sz + 10} {sx - 2} {sy + 3} {sz + 10} minecraft:oak_log",
                f"fill {sx + 2} {sy - 1} {sz + 10} {sx + 2} {sy + 3} {sz + 10} minecraft:oak_log",
                f"fill {sx - 2} {sy + 1} {sz + 7} {sx + 2} {sy + 1} {sz + 10} minecraft:spruce_planks",
                f"fill {sx - 2} {sy + 2} {sz + 7} {sx + 2} {sy + 3} {sz + 10} minecraft:spruce_planks hollow",
                f"fill {sx - 3} {sy + 4} {sz + 6} {sx + 3} {sy + 4} {sz + 11} minecraft:spruce_planks",
                f"setblock {sx} {sy + 2} {sz + 7} minecraft:air",
                f"setblock {sx} {sy + 3} {sz + 7} minecraft:air",
                f"summon minecraft:witch {sx} {sy} {sz + 4} {{NoAI:1b,Rotation:[180f,0f]}}",
                "effect give @s minecraft:poison 25 1",
                f"tp @s {sx} {sy} {sz} 0 4",
            ],
            "settle": 2.5,
            "duration_s": 5.5,
        },
        {
            "id": "12-effect-wither",
            "label": "Withering",
            "tp_first": ("minecraft:the_nether", nx, ny, nz),
            "commands": [
                *reset_n,
                f"fill {nx - 8} {ny - 1} {nz - 6} {nx + 8} {ny - 1} {nz + 12} minecraft:blackstone",
                f"fill {nx - 5} {ny} {nz + 8} {nx - 5} {ny + 4} {nz + 8} minecraft:polished_basalt",
                f"fill {nx + 5} {ny} {nz + 8} {nx + 5} {ny + 4} {nz + 8} minecraft:polished_basalt",
                f"setblock {nx - 5} {ny + 5} {nz + 8} minecraft:soul_fire",
                f"setblock {nx + 5} {ny + 5} {nz + 8} minecraft:soul_fire",
                f"summon minecraft:wither {nx} {ny + 1} {nz + 6} {{NoAI:1b,Rotation:[180f,0f]}}",
                "effect give @s minecraft:wither 25 1",
                f"tp @s {nx} {ny} {nz} 0 -2",
            ],
            "settle": 2.5,
            "duration_s": 5.5,
        },
        {
            "id": "13-effect-freezing",
            "label": "Freezing",
            "tp_first": ("minecraft:overworld", ix, iy, iz),
            "commands": [
                *reset_i, "time set noon", "weather clear",
                f"fill {ix - 8} {iy - 1} {iz - 6} {ix + 8} {iy - 1} {iz + 12} minecraft:snow_block",
                f"fill {ix - 3} {iy} {iz + 5} {ix + 3} {iy + 2} {iz + 10} minecraft:snow_block",
                f"fill {ix - 2} {iy + 3} {iz + 6} {ix + 2} {iy + 3} {iz + 9} minecraft:snow_block",
                f"fill {ix - 1} {iy} {iz + 4} {ix + 1} {iy + 1} {iz + 5} minecraft:snow_block",
                f"setblock {ix} {iy} {iz + 4} minecraft:air",
                f"setblock {ix} {iy + 1} {iz + 4} minecraft:air",
                f"setblock {ix} {iy} {iz + 5} minecraft:air",
                f"setblock {ix} {iy + 1} {iz + 5} minecraft:air",
                f"setblock {ix - 2} {iy + 1} {iz + 5} minecraft:ice",
                f"setblock {ix + 2} {iy + 1} {iz + 5} minecraft:ice",
                f"tp @s {ix} {iy} {iz} 0 0",
            ],
            "settle": 1.2,
            "timed_commands": [
                (0.8, f"setblock {ix} {iy} {iz} minecraft:powder_snow"),
            ],
            "duration_s": 8.0,
        },
        {
            "id": "14-hud-bars-compass",
            "label": "Status Bars & Compass",
            "tp_first": ("minecraft:overworld", px, py, pz),
            "commands": [*reset_p, *meadow_p, "time set noon", "weather clear", "give @s minecraft:compass 1", f"tp @s {px} {py} {pz} 0 0"],
            "settle": 2.5,
            "timed_commands": [
                (round(i * 0.10, 3), f"tp @s {px} {py} {pz} {(i * 6) % 360} 0")
                for i in range(1, 61)
            ],
            "duration_s": 6.2,
        },
        {
            "id": "09-block-nether-portal",
            "label": "Nether Portal",
            "tp_first": ("minecraft:overworld", px, py, pz),
            "commands": [
                *reset_p, "time set noon", "weather clear",
                f"fill {px - 4} {py - 1} {pz + 1} {px + 4} {py - 1} {pz + 6} minecraft:netherrack",
                f"fill {px - 2} {py} {pz + 3} {px + 2} {py + 4} {pz + 3} minecraft:obsidian",
                f"fill {px - 1} {py + 1} {pz + 3} {px + 1} {py + 3} {pz + 3} minecraft:nether_portal",
                f"setblock {px} {py} {pz} minecraft:nether_portal",
                f"setblock {px} {py + 1} {pz} minecraft:nether_portal",
                f"tp @s {px} {py} {pz} 0 0",
            ],
            "settle": 1.6,
            "duration_s": 5.0,
        },
        {
            "id": "10-effect-on-fire",
            "label": "On Fire",
            "tp_first": ("minecraft:the_nether", nx, ny, nz),
            "commands": [
                *reset_n,
                f"fill {nx - 2} {ny - 1} {nz + 2} {nx + 2} {ny - 1} {nz + 4} minecraft:netherrack",
                f"fill {nx - 2} {ny} {nz + 2} {nx + 2} {ny} {nz + 4} minecraft:fire",
                f"setblock {nx} {ny - 1} {nz} minecraft:netherrack",
                f"setblock {nx} {ny} {nz} minecraft:fire",
                f"tp @s {nx} {ny} {nz} 0 10",
            ],
            "settle": 2.0,
            "duration_s": 5.5,
        },
    ]


class HorizonMcpClient:
    def __init__(self, launcher_exe: str):
        self._lock = threading.Lock()
        self.proc = subprocess.Popen(
            [launcher_exe, "mcp"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        self.req_id = 0
        self.call("initialize", {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "minelights-showcase", "version": "1.0"},
        })
        self.notify("notifications/initialized", {})

    def notify(self, method: str, params: dict) -> None:
        with self._lock:
            self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": method, "params": params}) + "\n")
            self.proc.stdin.flush()

    def call(self, method: str, params: dict) -> dict:
        with self._lock:
            self.req_id += 1
            rid = self.req_id
            self.proc.stdin.write(json.dumps({"jsonrpc": "2.0", "id": rid, "method": method, "params": params}) + "\n")
            self.proc.stdin.flush()
            while True:
                line = self.proc.stdout.readline()
                if not line:
                    raise RuntimeError(f"MCP closed while waiting for {method}")
                data = json.loads(line)
                if data.get("id") == rid:
                    return data

    def tool(self, name: str, args: dict | None = None) -> dict:
        return self.call("tools/call", {"name": name, "arguments": args or {}})

    def command_text(self, cmd: str) -> str:
        res = self.tool("game_command", {"command": cmd})
        return "\n".join(c.get("text", "") for c in res.get("result", {}).get("content", []) if c.get("type") == "text")

    def screenshot(self, out_path: str) -> int:
        t0 = time.time() * 1000.0
        res = self.tool("game_screenshot", {})
        t1 = time.time() * 1000.0
        ts_ms = int((t0 + t1) / 2.0)
        for item in res.get("result", {}).get("content", []):
            if item.get("type") == "image" and item.get("data"):
                with open(out_path, "wb") as fp:
                    fp.write(base64.b64decode(item["data"]))
                return ts_ms
        raise RuntimeError(f"No image returned by game_screenshot: {res}")

    def close(self) -> None:
        try:
            self.tool("game_quit", {})
        except Exception:
            pass
        self.proc.terminate()


def _descendant_pids(root_pid: int) -> set:
    """Return set of PIDs that are descendants of root_pid (using Win32 Toolhelp snapshot)."""
    kernel32 = ctypes.windll.kernel32
    TH32CS_SNAPPROCESS = 0x00000002

    class PROCESSENTRY32W(ctypes.Structure):
        _fields_ = [
            ("dwSize", ctypes.wintypes.DWORD),
            ("cntUsage", ctypes.wintypes.DWORD),
            ("th32ProcessID", ctypes.wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
            ("th32ModuleID", ctypes.wintypes.DWORD),
            ("cntThreads", ctypes.wintypes.DWORD),
            ("th32ParentProcessID", ctypes.wintypes.DWORD),
            ("pcPriClassBase", ctypes.c_long),
            ("dwFlags", ctypes.wintypes.DWORD),
            ("szExeFile", ctypes.c_wchar * 260),
        ]

    snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    if snap == ctypes.c_void_p(-1).value:
        return set()
    parent_map: Dict[int, List[int]] = {}
    try:
        pe = PROCESSENTRY32W()
        pe.dwSize = ctypes.sizeof(PROCESSENTRY32W)
        if kernel32.Process32FirstW(snap, ctypes.byref(pe)):
            while True:
                parent_map.setdefault(pe.th32ParentProcessID, []).append(pe.th32ProcessID)
                if not kernel32.Process32NextW(snap, ctypes.byref(pe)):
                    break
    finally:
        kernel32.CloseHandle(snap)

    desc = set()
    stack = [root_pid]
    while stack:
        cur = stack.pop()
        for child in parent_map.get(cur, []):
            if child not in desc:
                desc.add(child)
                stack.append(child)
    return desc


def find_horizon_window_bbox(parent_pid: int) -> Optional[Tuple[int, int, int, int]]:
    """Locate the visible Horizon game window spawned by `parent_pid` in physical screen pixels."""
    if sys.platform != "win32" or ImageGrab is None:
        return None
    user32 = ctypes.windll.user32
    try:
        user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
    except Exception:
        try:
            user32.SetProcessDPIAware()
        except Exception:
            pass

    allowed_pids = _descendant_pids(parent_pid) | {parent_pid}
    matches: List[Tuple[int, str, Tuple[int, int, int, int]]] = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM)
    def enum_cb(hwnd, _lparam):
        if not user32.IsWindowVisible(hwnd) or user32.IsIconic(hwnd):
            return True
        pid = ctypes.wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if pid.value not in allowed_pids:
            return True
        rect = ctypes.wintypes.RECT()
        if not user32.GetClientRect(hwnd, ctypes.byref(rect)):
            return True
        w, h = rect.right - rect.left, rect.bottom - rect.top
        if w < 400 or h < 300:
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        pt = ctypes.wintypes.POINT(0, 0)
        user32.ClientToScreen(hwnd, ctypes.byref(pt))
        bbox = (pt.x, pt.y, pt.x + w, pt.y + h)
        matches.append((hwnd, buf.value, bbox))
        return True

    user32.EnumWindows(enum_cb, 0)
    if not matches:
        return None
    matches.sort(key=lambda m: (m[2][2] - m[2][0]) * (m[2][3] - m[2][1]), reverse=True)
    hwnd, title, bbox = matches[0]
    try:
        # Place Horizon above other windows (SWP_NOSIZE|SWP_NOMOVE|SWP_NOACTIVATE = 0x0013)
        user32.SetWindowPos(hwnd, ctypes.c_void_p(-1), 0, 0, 0, 0, 0x0013)
        user32.SetWindowPos(hwnd, ctypes.c_void_p(-2), 0, 0, 0, 0, 0x0013)
    except Exception:
        pass
    print(f"[capture] Locked onto Horizon child window {title!r} bbox={bbox} ({bbox[2]-bbox[0]}x{bbox[3]-bbox[1]})", flush=True)
    return bbox


def capture_burst(
    mcp: HorizonMcpClient,
    sc_dir: str,
    label: str,
    duration_s: float,
    fps: float,
    timed_commands: List[Tuple[float, str]],
    bbox: Optional[Tuple[int, int, int, int]],
) -> List[Dict[str, Any]]:
    """Capture synced frames at `fps` into RAM, firing timed MCP commands on a helper thread."""
    stop_evt = threading.Event()
    t_start_mono = time.perf_counter()

    def cmd_worker():
        for delay_s, cmd in sorted(timed_commands, key=lambda x: x[0]):
            wait = delay_s - (time.perf_counter() - t_start_mono)
            if wait > 0:
                if stop_evt.wait(wait):
                    return
            if stop_evt.is_set():
                return
            try:
                mcp.tool("game_command", {"command": cmd})
            except Exception as exc:
                print(f"[capture] timed cmd error ({cmd}): {exc}", flush=True)

    worker = threading.Thread(target=cmd_worker, daemon=True) if timed_commands else None
    if worker:
        worker.start()

    buf: List[Tuple[int, Any]] = []
    if bbox is not None and ImageGrab is not None:
        step = 1.0 / max(1.0, fps)
        n_target = max(1, int(round(duration_s * fps)))
        for i in range(n_target):
            target_t = t_start_mono + i * step
            now = time.perf_counter()
            if target_t > now:
                time.sleep(target_t - now)
            t0 = time.time() * 1000.0
            img = ImageGrab.grab(bbox=bbox)
            t1 = time.time() * 1000.0
            ts_ms = int((t0 + t1) / 2.0)
            buf.append((ts_ms, img))
    else:
        # Fallback to MCP screenshots if window capture unavailable
        end_t = t_start_mono + duration_s
        i = 0
        while time.perf_counter() < end_t:
            fname = f"frame-{i:04d}.png"
            ts_ms = mcp.screenshot(os.path.join(sc_dir, fname))
            buf.append((ts_ms, fname))
            i += 1

    stop_evt.set()
    if worker:
        worker.join(timeout=2.0)

    # Flush RAM-buffered images to disk in parallel so capture loop had zero disk jitter
    entries: List[Dict[str, Any]] = []
    if buf and not isinstance(buf[0][1], str):
        def _save_one(item):
            idx, ts_ms, img = item
            fname = f"frame-{idx:04d}.png"
            img.save(os.path.join(sc_dir, fname), compress_level=1)
            return {"ts_ms": ts_ms, "file": fname, "label": label}

        with ThreadPoolExecutor(max_workers=min(16, os.cpu_count() or 4)) as ex:
            entries = list(ex.map(_save_one, [(i, ts, im) for i, (ts, im) in enumerate(buf)]))
    else:
        entries = [{"ts_ms": ts, "file": fn, "label": label} for ts, fn in buf]
    return entries


def locate_biome(mcp: HorizonMcpClient, biome_id: str, fallback: Tuple[int, int, int]) -> Tuple[int, int, int]:
    txt = mcp.command_text(f"locate biome {biome_id}")
    m = re.search(r'\[\s*(-?\d+)\s*,\s*(?:~|-?\d+)\s*,\s*(-?\d+)\s*\]', txt)
    if m:
        bx, bz = int(m.group(1)), int(m.group(2))
        print(f"[capture] Located {biome_id} at ({bx}, 120, {bz})", flush=True)
        return bx, 120, bz
    print(f"[capture] Could not locate {biome_id}, using fallback {fallback}", flush=True)
    return fallback


def patch_options_for_clean_hud() -> None:
    opts_path = os.path.join(os.environ.get("APPDATA", ""), "horizon", "options.txt")
    if not os.path.exists(opts_path):
        return
    with open(opts_path, encoding="utf-8") as fp:
        lines = fp.readlines()
    overrides = {
        "tutorialStep": "none",
        "chatVisibility": "2",
        "chatOpacity": "0.0",
    }
    seen = set()
    new_lines = []
    for line in lines:
        if ":" in line:
            k = line.split(":", 1)[0]
            if k in overrides:
                new_lines.append(f"{k}:{overrides[k]}\n")
                seen.add(k)
                continue
        new_lines.append(line)
    for k, v in overrides.items():
        if k not in seen:
            new_lines.append(f"{k}:{v}\n")
    with open(opts_path, "w", encoding="utf-8") as fp:
        fp.writelines(new_lines)


def main():
    p = argparse.ArgumentParser(description="Capture synced Horizon + virtual OpenRGB showcase scenarios")
    p.add_argument("--launcher", required=True)
    p.add_argument("--version", required=True)
    p.add_argument("--world", default="minelights-showcase-v6")
    p.add_argument("--out", default="recordings")
    p.add_argument("--port", type=int, default=16742)
    p.add_argument("--fps", type=float, default=20.0, help="Target window-capture FPS (default 20)")
    p.add_argument("--only", default="")
    args = p.parse_args()

    patch_options_for_clean_hud()

    os.makedirs(args.out, exist_ok=True)
    rgb_log = os.path.join(args.out, "rgb_frames.jsonl")
    if os.path.exists(rgb_log):
        os.remove(rgb_log)

    fake_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fake_openrgb_server.py")
    orgb = subprocess.Popen([sys.executable, fake_script, "--port", str(args.port), "--out", rgb_log])
    time.sleep(1.0)

    selected = {s.strip() for s in args.only.split(",") if s.strip()} if args.only else None
    mcp = HorizonMcpClient(args.launcher)
    try:
        mcp.tool("play", {"version": args.version, "world": args.world, "creative": False})
        mcp.tool("game_wait_ready", {})
        time.sleep(2.0)

        bbox = find_horizon_window_bbox(mcp.proc.pid)
        if bbox is None:
            print("[capture] WARNING: Horizon window not found; falling back to slow MCP screenshots", flush=True)

        for cmd in (
            "gamerule sendCommandFeedback false",
            "gamerule doMobLoot false",
            "gamerule doTileDrops false",
            "gamerule fall_damage false",
            "minelights set notify-missing-server off",
            "minelights set check-server-updates off",
            "minelights set notify-server-download-progress off",
            f"minelights openrgb add 127.0.0.1 {args.port}",
            "minelights refresh",
        ):
            mcp.tool("game_command", {"command": cmd})
            time.sleep(0.2)

        plains = locate_biome(mcp, "minecraft:plains", (0, 120, 0))
        swamp = locate_biome(mcp, "minecraft:swamp", plains)
        snowy = locate_biome(mcp, "minecraft:snowy_plains", plains)
        scenarios = build_scenarios({"plains": plains, "swamp": swamp, "snowy": snowy})
        time.sleep(11.0)
        if not os.path.exists(rgb_log) or os.path.getsize(rgb_log) == 0:
            raise RuntimeError(
                f"No OpenRGB frames received at {rgb_log}! "
                f"Check that --version ({args.version}) is a native Horizon build with MineLights enabled."
            )
        print(f"[capture] Verified OpenRGB stream active ({os.path.getsize(rgb_log)} bytes so far)", flush=True)

        for sc in scenarios:
            if selected and sc["id"] not in selected:
                continue
            sc_dir = os.path.join(args.out, sc["id"])
            os.makedirs(sc_dir, exist_ok=True)
            manifest = os.path.join(sc_dir, "frames.jsonl")

            # Pre-teleport in creative with slow_falling so player stays at y=120 while chunks load
            if "tp_first" in sc:
                dim, tx, ty, tz = sc["tp_first"]
                mcp.tool("game_command", {"command": "gamemode creative"})
                mcp.tool("game_command", {"command": "effect give @s minecraft:slow_falling 5 0 true"})
                mcp.tool("game_command", {"command": f"execute in {dim} run tp @s {tx} {ty} {tz} 0 0"})
                time.sleep(1.8)

            for cmd in sc.get("commands", []):
                mcp.tool("game_command", {"command": cmd})
                time.sleep(0.14)
            mcp.tool("game_command", {"command": "kill @e[type=minecraft:item]"})
            time.sleep(sc.get("settle", 2.5))

            # Refresh bbox in case window moved/resized
            cur_bbox = find_horizon_window_bbox(mcp.proc.pid) or bbox
            entries = capture_burst(
                mcp=mcp,
                sc_dir=sc_dir,
                label=sc["label"],
                duration_s=float(sc.get("duration_s", 5.5)),
                fps=args.fps,
                timed_commands=sc.get("timed_commands", []),
                bbox=cur_bbox,
            )
            with open(manifest, "w", encoding="utf-8") as fp:
                for e in entries:
                    fp.write(json.dumps(e) + "\n")

            if os.path.exists(rgb_log):
                with open(rgb_log, "rb") as src, open(os.path.join(sc_dir, "rgb_frames.jsonl"), "wb") as dst:
                    dst.write(src.read())
            dur = (entries[-1]["ts_ms"] - entries[0]["ts_ms"]) / 1000.0 if len(entries) >= 2 else 0.0
            eff = (len(entries) - 1) / dur if dur > 0 else 0.0
            print(f"[capture] Finished {sc['id']}: {len(entries)} frames in {dur:.2f}s ({eff:.1f} fps)", flush=True)

        mcp.tool("game_command", {"command": "minelights openrgb remove 1"})
    finally:
        mcp.close()
        orgb.terminate()


if __name__ == "__main__":
    main()
