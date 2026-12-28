#!/usr/bin/env python3
"""Virtual OpenRGB SDK server for recording MineLights RGB lighting frames.

Advertises a clean 3-device desk setup (full-size 104-key mechanical keyboard,
extended RGB mousemat, and RGB gaming mouse) over the OpenRGB SDK protocol
(default 127.0.0.1:6742) and logs every LED update as timestamped JSONL.

Usage:
    python fake_openrgb_server.py --out recordings/rgb_frames.jsonl
"""

import argparse
import json
import socket
import struct
import threading
import time
from typing import List, Tuple

from keyboard_layout import CASE_FAN_LEDS, KEYBOARD_LED_NAMES, MOUSE_LEDS, MOUSEMAT_LEDS

ORGB_MAGIC = b"ORGB"
MAX_PROTOCOL_VERSION = 4

# OpenRGB device types
DEV_TYPE_KEYBOARD = 5
DEV_TYPE_MOUSE = 6
DEV_TYPE_MOUSEMAT = 7
DEV_TYPE_COOLER = 9

# OpenRGB mode flags
MODE_FLAG_HAS_PER_LED_COLOR = 1 << 5
MODE_FLAG_MANUAL_SAVE = 1 << 6
MODE_COLOR_PER_LED = 1

# OpenRGB zone types
ZONE_TYPE_LINEAR = 1
ZONE_TYPE_MATRIX = 2

# OpenRGB packet IDs
PKT_REQUEST_CONTROLLER_COUNT = 0
PKT_REQUEST_CONTROLLER_DATA = 1
PKT_REQUEST_PROTOCOL_VERSION = 40
PKT_SET_CLIENT_NAME = 50
PKT_REQUEST_PROFILE_LIST = 150
PKT_RESIZE_ZONE = 1000
PKT_UPDATE_LEDS = 1050
PKT_UPDATE_ZONE_LEDS = 1051
PKT_UPDATE_SINGLE_LED = 1052
PKT_SET_CUSTOM_MODE = 1100
PKT_UPDATE_MODE = 1101


def pack_str(s: str) -> bytes:
    encoded = s.encode("utf-8") + b"\x00"
    return struct.pack("<H", len(encoded)) + encoded


def pack_color(rgb: Tuple[int, int, int]) -> bytes:
    return struct.pack("<BBBB", rgb[0] & 0xFF, rgb[1] & 0xFF, rgb[2] & 0xFF, 0)


class VirtualDevice:
    def __init__(self, index: int, dev_type: int, name: str, vendor: str, led_names: List[str]):
        self.index = index
        self.dev_type = dev_type
        self.name = name
        self.vendor = vendor
        self.led_names = led_names
        self.colors: List[Tuple[int, int, int]] = [(0, 0, 0)] * len(led_names)

    def serialize(self, protocol_version: int) -> bytes:
        buf = bytearray()
        buf += struct.pack("<I", self.dev_type)
        buf += pack_str(self.name)
        if protocol_version >= 1:
            buf += pack_str(self.vendor)
        buf += pack_str(f"Virtual {self.name} for MineLights showcase")
        buf += pack_str("1.0")
        buf += pack_str(f"ML-VIRT-{self.index:02d}")
        buf += pack_str(f"VIRTUAL:{self.index}")

        # Single Direct mode (serialized by protocol version)
        buf += struct.pack("<Hi", 1, 0)  # num_modes, active_mode
        mode = bytearray()
        mode += pack_str("Direct")
        mode += struct.pack("<I", 0)  # value
        mode += struct.pack("<I", MODE_FLAG_HAS_PER_LED_COLOR)
        mode += struct.pack("<II", 0, 0)  # speed_min, speed_max
        if protocol_version >= 3:
            mode += struct.pack("<II", 0, 100)  # brightness_min, brightness_max
        mode += struct.pack("<II", 0, 0)  # colors_min, colors_max
        mode += struct.pack("<I", 0)  # speed
        if protocol_version >= 3:
            mode += struct.pack("<I", 100)  # brightness
        mode += struct.pack("<II", 0, MODE_COLOR_PER_LED)  # direction, color_mode
        mode += struct.pack("<H", 0)  # num_mode_colors
        buf += mode

        # Single zone containing all LEDs
        n = len(self.led_names)
        buf += struct.pack("<H", 1)  # num_zones
        buf += pack_str("All LEDs")
        buf += struct.pack("<IIIIH", ZONE_TYPE_LINEAR, n, n, n, 0)
        if protocol_version >= 4:
            buf += struct.pack("<H", 0)  # num_segments

        # LEDs
        buf += struct.pack("<H", n)
        for i, led_name in enumerate(self.led_names):
            buf += pack_str(led_name)
            buf += struct.pack("<I", i)

        # Colors
        buf += struct.pack("<H", n)
        for rgb in self.colors:
            buf += pack_color(rgb)

        if protocol_version >= 2:
            buf += struct.pack("<H", 0)  # num_alt_names

        # Prepend total data_size (including itself)
        total = len(buf) + 4
        return struct.pack("<I", total) + bytes(buf)


def build_devices() -> List[VirtualDevice]:
    return [
        VirtualDevice(0, DEV_TYPE_KEYBOARD, "Virtual Keyboard", "MineLights", KEYBOARD_LED_NAMES),
        VirtualDevice(1, DEV_TYPE_MOUSEMAT, "Virtual Mousemat", "MineLights", MOUSEMAT_LEDS),
        VirtualDevice(2, DEV_TYPE_MOUSE, "Virtual Mouse", "MineLights", MOUSE_LEDS),
        VirtualDevice(3, DEV_TYPE_COOLER, "Virtual Case Fan", "MineLights", CASE_FAN_LEDS),
    ]


class FrameRecorder:
    def __init__(self, out_path: str):
        self.out_path = out_path
        self.lock = threading.Lock()
        self.fp = open(out_path, "a", encoding="utf-8") if out_path else None
        self.frames = 0

    def record(self, device: VirtualDevice) -> None:
        if not self.fp:
            return
        entry = {
            "ts_ms": int(time.time() * 1000),
            "device": device.index,
            "name": device.name,
            "leds": [list(c) for c in device.colors],
        }
        with self.lock:
            self.fp.write(json.dumps(entry) + "\n")
            self.fp.flush()
            self.frames += 1

    def close(self) -> None:
        with self.lock:
            if self.fp:
                self.fp.close()
                self.fp = None


def read_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise EOFError("client closed connection")
        buf += chunk
    return bytes(buf)


def send_packet(sock: socket.socket, dev_idx: int, pkt_id: int, data: bytes = b"") -> None:
    sock.sendall(ORGB_MAGIC + struct.pack("<III", dev_idx, pkt_id, len(data)) + data)


def handle_client(conn: socket.socket, addr, devices: List[VirtualDevice], recorder: FrameRecorder, lock: threading.Lock):
    proto = 0
    print(f"[fake-openrgb] Client connected from {addr}", flush=True)
    try:
        while True:
            hdr = read_exact(conn, 16)
            magic, dev_idx, pkt_id, size = struct.unpack("<4sIII", hdr)
            if magic != ORGB_MAGIC:
                break
            data = read_exact(conn, size) if size > 0 else b""

            if pkt_id == PKT_REQUEST_PROTOCOL_VERSION:
                requested = struct.unpack("<I", data[:4])[0] if len(data) >= 4 else 0
                proto = min(requested, MAX_PROTOCOL_VERSION)
                send_packet(conn, 0, PKT_REQUEST_PROTOCOL_VERSION, struct.pack("<I", proto))
            elif pkt_id == PKT_SET_CLIENT_NAME:
                name = data.rstrip(b"\x00").decode("utf-8", "replace")
                print(f"[fake-openrgb] Client name: {name} (proto v{proto})", flush=True)
            elif pkt_id == PKT_REQUEST_CONTROLLER_COUNT:
                send_packet(conn, 0, PKT_REQUEST_CONTROLLER_COUNT, struct.pack("<I", len(devices)))
            elif pkt_id == PKT_REQUEST_CONTROLLER_DATA:
                if 0 <= dev_idx < len(devices):
                    with lock:
                        payload = devices[dev_idx].serialize(proto)
                    send_packet(conn, dev_idx, PKT_REQUEST_CONTROLLER_DATA, payload)
            elif pkt_id == PKT_REQUEST_PROFILE_LIST:
                send_packet(conn, 0, PKT_REQUEST_PROFILE_LIST, struct.pack("<IH", 6, 0))
            elif pkt_id == PKT_UPDATE_LEDS:
                if 0 <= dev_idx < len(devices) and len(data) >= 6:
                    _, num_colors = struct.unpack_from("<IH", data, 0)
                    dev = devices[dev_idx]
                    with lock:
                        for i in range(min(num_colors, len(dev.colors))):
                            off = 6 + i * 4
                            if off + 3 <= len(data):
                                r, g, b = struct.unpack_from("<BBB", data, off)
                                dev.colors[i] = (r, g, b)
                    recorder.record(dev)
            elif pkt_id == PKT_UPDATE_ZONE_LEDS:
                if 0 <= dev_idx < len(devices) and len(data) >= 10:
                    _, _, num_colors = struct.unpack_from("<IIH", data, 0)
                    dev = devices[dev_idx]
                    with lock:
                        for i in range(min(num_colors, len(dev.colors))):
                            off = 10 + i * 4
                            if off + 3 <= len(data):
                                r, g, b = struct.unpack_from("<BBB", data, off)
                                dev.colors[i] = (r, g, b)
                    recorder.record(dev)
            elif pkt_id == PKT_UPDATE_SINGLE_LED:
                if 0 <= dev_idx < len(devices) and len(data) >= 8:
                    led_idx, r, g, b = struct.unpack_from("<IBBB", data, 0)
                    dev = devices[dev_idx]
                    with lock:
                        if 0 <= led_idx < len(dev.colors):
                            dev.colors[led_idx] = (r, g, b)
                    recorder.record(dev)
            elif pkt_id in (PKT_RESIZE_ZONE, PKT_SET_CUSTOM_MODE, PKT_UPDATE_MODE):
                pass
    except (EOFError, ConnectionResetError, OSError):
        pass
    finally:
        conn.close()
        print(f"[fake-openrgb] Client disconnected: {addr} (total frames: {recorder.frames})", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Virtual OpenRGB SDK server for MineLights showcase capture")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=6742)
    parser.add_argument("--out", default="", help="JSONL file to append timestamped LED frames")
    args = parser.parse_args()

    devices = build_devices()
    recorder = FrameRecorder(args.out)
    lock = threading.Lock()

    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((args.host, args.port))
    srv.listen(8)
    print(f"[fake-openrgb] Listening on {args.host}:{args.port} with {len(devices)} virtual devices:", flush=True)
    for d in devices:
        print(f"  [{d.index}] {d.name} ({len(d.led_names)} LEDs)", flush=True)

    try:
        while True:
            conn, addr = srv.accept()
            t = threading.Thread(target=handle_client, args=(conn, addr, devices, recorder, lock), daemon=True)
            t.start()
    except KeyboardInterrupt:
        print("\n[fake-openrgb] Shutting down...", flush=True)
    finally:
        recorder.close()
        srv.close()


if __name__ == "__main__":
    main()
