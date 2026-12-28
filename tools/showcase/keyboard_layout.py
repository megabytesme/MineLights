"""Standard 104-key ANSI mechanical keyboard layout for the virtual RGB desk showcase.

Each entry is (openrgb_led_name, label, x_units, y_units, width_units, height_units).
LED names follow OpenRGB's standard `Key: ...` convention so MineLights maps
status bars, movement keys, and the numpad compass identically to real hardware.
"""

KEY_LAYOUT = [
    # Function row (y = 0)
    ("Key: Escape", "Esc", 0.0, 0.0, 1.0, 1.0),
    ("Key: F1", "F1", 2.0, 0.0, 1.0, 1.0),
    ("Key: F2", "F2", 3.0, 0.0, 1.0, 1.0),
    ("Key: F3", "F3", 4.0, 0.0, 1.0, 1.0),
    ("Key: F4", "F4", 5.0, 0.0, 1.0, 1.0),
    ("Key: F5", "F5", 6.5, 0.0, 1.0, 1.0),
    ("Key: F6", "F6", 7.5, 0.0, 1.0, 1.0),
    ("Key: F7", "F7", 8.5, 0.0, 1.0, 1.0),
    ("Key: F8", "F8", 9.5, 0.0, 1.0, 1.0),
    ("Key: F9", "F9", 11.0, 0.0, 1.0, 1.0),
    ("Key: F10", "F10", 12.0, 0.0, 1.0, 1.0),
    ("Key: F11", "F11", 13.0, 0.0, 1.0, 1.0),
    ("Key: F12", "F12", 14.0, 0.0, 1.0, 1.0),
    ("Key: Print Screen", "Prt", 15.25, 0.0, 1.0, 1.0),
    ("Key: Scroll Lock", "Scr", 16.25, 0.0, 1.0, 1.0),
    ("Key: Pause/Break", "Pse", 17.25, 0.0, 1.0, 1.0),

    # Number row (y = 1.25)
    ("Key: `", "`", 0.0, 1.25, 1.0, 1.0),
    ("Key: 1", "1", 1.0, 1.25, 1.0, 1.0),
    ("Key: 2", "2", 2.0, 1.25, 1.0, 1.0),
    ("Key: 3", "3", 3.0, 1.25, 1.0, 1.0),
    ("Key: 4", "4", 4.0, 1.25, 1.0, 1.0),
    ("Key: 5", "5", 5.0, 1.25, 1.0, 1.0),
    ("Key: 6", "6", 6.0, 1.25, 1.0, 1.0),
    ("Key: 7", "7", 7.0, 1.25, 1.0, 1.0),
    ("Key: 8", "8", 8.0, 1.25, 1.0, 1.0),
    ("Key: 9", "9", 9.0, 1.25, 1.0, 1.0),
    ("Key: 0", "0", 10.0, 1.25, 1.0, 1.0),
    ("Key: -", "-", 11.0, 1.25, 1.0, 1.0),
    ("Key: =", "=", 12.0, 1.25, 1.0, 1.0),
    ("Key: Backspace", "Bksp", 13.0, 1.25, 2.0, 1.0),
    ("Key: Insert", "Ins", 15.25, 1.25, 1.0, 1.0),
    ("Key: Home", "Hom", 16.25, 1.25, 1.0, 1.0),
    ("Key: Page Up", "PgU", 17.25, 1.25, 1.0, 1.0),
    ("Key: Num Lock", "Num", 18.5, 1.25, 1.0, 1.0),
    ("Key: Number Pad /", "/", 19.5, 1.25, 1.0, 1.0),
    ("Key: Number Pad *", "*", 20.5, 1.25, 1.0, 1.0),
    ("Key: Number Pad -", "-", 21.5, 1.25, 1.0, 1.0),

    # QWERTY row (y = 2.25)
    ("Key: Tab", "Tab", 0.0, 2.25, 1.5, 1.0),
    ("Key: Q", "Q", 1.5, 2.25, 1.0, 1.0),
    ("Key: W", "W", 2.5, 2.25, 1.0, 1.0),
    ("Key: E", "E", 3.5, 2.25, 1.0, 1.0),
    ("Key: R", "R", 4.5, 2.25, 1.0, 1.0),
    ("Key: T", "T", 5.5, 2.25, 1.0, 1.0),
    ("Key: Y", "Y", 6.5, 2.25, 1.0, 1.0),
    ("Key: U", "U", 7.5, 2.25, 1.0, 1.0),
    ("Key: I", "I", 8.5, 2.25, 1.0, 1.0),
    ("Key: O", "O", 9.5, 2.25, 1.0, 1.0),
    ("Key: P", "P", 10.5, 2.25, 1.0, 1.0),
    ("Key: [", "[", 11.5, 2.25, 1.0, 1.0),
    ("Key: ]", "]", 12.5, 2.25, 1.0, 1.0),
    ("Key: \\ (ANSI)", "\\", 13.5, 2.25, 1.5, 1.0),
    ("Key: Delete", "Del", 15.25, 2.25, 1.0, 1.0),
    ("Key: End", "End", 16.25, 2.25, 1.0, 1.0),
    ("Key: Page Down", "PgD", 17.25, 2.25, 1.0, 1.0),
    ("Key: Number Pad 7", "7", 18.5, 2.25, 1.0, 1.0),
    ("Key: Number Pad 8", "8", 19.5, 2.25, 1.0, 1.0),
    ("Key: Number Pad 9", "9", 20.5, 2.25, 1.0, 1.0),
    ("Key: Number Pad +", "+", 21.5, 2.25, 1.0, 2.0),

    # ASDF row (y = 3.25)
    ("Key: Caps Lock", "Caps", 0.0, 3.25, 1.75, 1.0),
    ("Key: A", "A", 1.75, 3.25, 1.0, 1.0),
    ("Key: S", "S", 2.75, 3.25, 1.0, 1.0),
    ("Key: D", "D", 3.75, 3.25, 1.0, 1.0),
    ("Key: F", "F", 4.75, 3.25, 1.0, 1.0),
    ("Key: G", "G", 5.75, 3.25, 1.0, 1.0),
    ("Key: H", "H", 6.75, 3.25, 1.0, 1.0),
    ("Key: J", "J", 7.75, 3.25, 1.0, 1.0),
    ("Key: K", "K", 8.75, 3.25, 1.0, 1.0),
    ("Key: L", "L", 9.75, 3.25, 1.0, 1.0),
    ("Key: ;", ";", 10.75, 3.25, 1.0, 1.0),
    ("Key: '", "'", 11.75, 3.25, 1.0, 1.0),
    ("Key: Enter", "Enter", 12.75, 3.25, 2.25, 1.0),
    ("Key: Number Pad 4", "4", 18.5, 3.25, 1.0, 1.0),
    ("Key: Number Pad 5", "5", 19.5, 3.25, 1.0, 1.0),
    ("Key: Number Pad 6", "6", 20.5, 3.25, 1.0, 1.0),

    # ZXCV row (y = 4.25)
    ("Key: Left Shift", "Shift", 0.0, 4.25, 2.25, 1.0),
    ("Key: Z", "Z", 2.25, 4.25, 1.0, 1.0),
    ("Key: X", "X", 3.25, 4.25, 1.0, 1.0),
    ("Key: C", "C", 4.25, 4.25, 1.0, 1.0),
    ("Key: V", "V", 5.25, 4.25, 1.0, 1.0),
    ("Key: B", "B", 6.25, 4.25, 1.0, 1.0),
    ("Key: N", "N", 7.25, 4.25, 1.0, 1.0),
    ("Key: M", "M", 8.25, 4.25, 1.0, 1.0),
    ("Key: ,", ",", 9.25, 4.25, 1.0, 1.0),
    ("Key: .", ".", 10.25, 4.25, 1.0, 1.0),
    ("Key: /", "/", 11.25, 4.25, 1.0, 1.0),
    ("Key: Right Shift", "Shift", 12.25, 4.25, 2.75, 1.0),
    ("Key: Up Arrow", "Up", 16.25, 4.25, 1.0, 1.0),
    ("Key: Number Pad 1", "1", 18.5, 4.25, 1.0, 1.0),
    ("Key: Number Pad 2", "2", 19.5, 4.25, 1.0, 1.0),
    ("Key: Number Pad 3", "3", 20.5, 4.25, 1.0, 1.0),
    ("Key: Number Pad Enter", "Ent", 21.5, 4.25, 1.0, 2.0),

    # Bottom row (y = 5.25)
    ("Key: Left Control", "Ctrl", 0.0, 5.25, 1.25, 1.0),
    ("Key: Left Windows", "Win", 1.25, 5.25, 1.25, 1.0),
    ("Key: Left Alt", "Alt", 2.5, 5.25, 1.25, 1.0),
    ("Key: Space", "", 3.75, 5.25, 6.25, 1.0),
    ("Key: Right Alt", "Alt", 10.0, 5.25, 1.25, 1.0),
    ("Key: Right Windows", "Fn", 11.25, 5.25, 1.25, 1.0),
    ("Key: Menu", "Menu", 12.5, 5.25, 1.25, 1.0),
    ("Key: Right Control", "Ctrl", 13.75, 5.25, 1.25, 1.0),
    ("Key: Left Arrow", "L", 15.25, 5.25, 1.0, 1.0),
    ("Key: Down Arrow", "D", 16.25, 5.25, 1.0, 1.0),
    ("Key: Right Arrow", "R", 17.25, 5.25, 1.0, 1.0),
    ("Key: Number Pad 0", "0", 18.5, 5.25, 2.0, 1.0),
    ("Key: Number Pad .", ".", 20.5, 5.25, 1.0, 1.0),
]

KEYBOARD_WIDTH_UNITS = 22.5
KEYBOARD_HEIGHT_UNITS = 6.25

# Extended RGB mousemat: 16 perimeter LEDs ordered clockwise starting top-left
MOUSEMAT_LEDS = [f"LED {i + 1}" for i in range(16)]

# Gaming mouse: 4 lighting zones
MOUSE_LEDS = ["Logo", "Scroll Wheel", "Front Left", "Front Right"]

# Desktop tower 230mm case fan: inner hub ring of 8 individually addressable LEDs
CASE_FAN_LEDS = [f"Fan LED {i + 1}" for i in range(8)]

KEYBOARD_LED_NAMES = [entry[0] for entry in KEY_LAYOUT]
