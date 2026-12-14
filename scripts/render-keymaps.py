#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["cairosvg==2.8.2"]
# ///
"""Render the current C keymap using the original Keyboard Layout Editor geometry.

Geometry/style source (Mat's original README link, commit 87518bd):
https://gist.github.com/meagerfindings/58a85096e0ad0f343b57ea005121b261
No KLE service or QMK checkout is needed. Unknown keycodes fail instead of disappearing.
"""

import argparse
from html import escape
from pathlib import Path
import re

import cairocffi as cairo
import cairosvg

ROOT = Path(__file__).resolve().parents[1]
LAYERS = {
    "BASE": ("base-layer", "Base", "QWERTY · tap / hold functions shown on each key"),
    "SYMBL": ("symbol-layer", "Symbols", "Hold Enter on BASE"),
    "MEDIA": ("mouse-layer", "Mouse & media", "Hold J or left Ctrl on BASE · or toggle with either MEDIA key"),
    "MKDWN": ("markdown-layer", "Markdown", "Hold F or Delete on BASE"),
    "ARROWS": ("arrows-layer", "Arrows & navigation", "Hold Space on BASE"),
    "NUM": ("numpad-layer", "Numpad", "Hold Backspace on BASE"),
}


def split_args(text):
    """Split C macro arguments without splitting nested modifier/layer calls."""
    args, start, depth = [], 0, 0
    for i, char in enumerate(text):
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        elif char == "," and depth == 0:
            args.append(text[start:i].strip())
            start = i + 1
    if text[start:].strip():
        args.append(text[start:].strip())
    return args


def read_layers():
    source = (ROOT / "keymap.c").read_text()
    source = re.sub(r"/\*.*?\*/|//[^\n]*", "", source, flags=re.S)
    layers = {}
    for match in re.finditer(r"\[(\w+)\]\s*=\s*LAYOUT_ergodox\(", source):
        start, depth, end = match.end(), 1, match.end()
        while depth:
            if source[end] == "(":
                depth += 1
            elif source[end] == ")":
                depth -= 1
            end += 1
        layers[match[1]] = split_args(source[start:end - 1])
    if list(layers) != list(LAYERS):
        raise ValueError(f"Update render metadata for changed layers: {list(layers)}")
    if any(len(keys) != 76 for keys in layers.values()):
        raise ValueError("Every ErgoDox layer must have exactly 76 keys")
    return layers


LABELS = {
    "_______": ["▽"], "XXXXXXX": ["Disabled"],
    "KC_EQUAL": ["="], "KC_MINUS": ["-"], "KC_TAB": ["Tab"],
    "KC_GRAVE": ["`"], "KC_ESCAPE": ["Esc"], "KC_HOME": ["Home"],
    "KC_END": ["End"], "KC_DELETE": ["Delete"], "KC_BSPC": ["Backspace"],
    "KC_ENTER": ["Enter"], "KC_SPACE": ["Space"], "KC_LCTL": ["Ctrl"],
    "KC_BSLS": ["\\"], "KC_QUOTE": ["'"], "KC_COMMA": [","],
    "KC_DOT": ["."], "KC_SLASH": ["/"], "KC_DLR": ["$"],
    "KC_AMPR": ["&"], "KC_PIPE": ["|"], "KC_HASH": ["#"],
    "KC_EXLM": ["!"], "KC_AT": ["@"], "KC_PERC": ["%"],
    "KC_CIRC": ["^"], "KC_TILD": ["~"], "KC_PAST": ["KP *"],
    "KC_LBRC": ["["], "KC_RBRC": ["]"], "KC_LPRN": ["("], "KC_RPRN": [")"],
    "KC_ASTR": ["*"], "KC_PLUS": ["+"], "KC_KP_SLASH": ["KP /"],
    "KC_KP_0": ["KP 0"], "KC_KP_ENTER": ["KP Enter"], "KC_PENT": ["KP Enter"],
    "KC_LEFT": ["←"], "KC_RIGHT": ["→"], "KC_UP": ["↑"], "KC_DOWN": ["↓"],
    "KC_MS_UP": ["Mouse ↑"], "KC_MS_DOWN": ["Mouse ↓"],
    "KC_MS_LEFT": ["Mouse ←"], "KC_MS_RIGHT": ["Mouse →"],
    "KC_MS_WH_UP": ["Wheel ↑"], "KC_MS_WH_DOWN": ["Wheel ↓"],
    "KC_MS_WH_LEFT": ["Wheel ←"], "KC_MS_WH_RIGHT": ["Wheel →"],
    "KC_MS_BTN1": ["Left click"], "KC_MS_BTN2": ["Right click"],
    "KC_AUDIO_VOL_DOWN": ["Vol -"], "KC_AUDIO_VOL_UP": ["Vol +"],
    "KC_AUDIO_MUTE": ["Mute"], "KC_MEDIA_PLAY_PAUSE": ["Play/pause"],
    "KC_MEDIA_PREV_TRACK": ["Previous"], "KC_MEDIA_NEXT_TRACK": ["Next"],
    "QK_BOOT": ["Bootloader"], "S_CMD_S": ["S", "hold Cmd"],
    "CHRM_L": ["Browser ←", "Cmd+Opt+←"], "CHRM_R": ["Browser →", "Cmd+Opt+→"],
    "NO_REPEAT_SCLN": [";", "no repeat"],
    "MD_LINK": ["Screen UI", "hold: link", "paste URL"],
    "M_GREATER": ["> + space"], "M_LINK": ["[]()"],
    "PAST_PS": ["Paste", "hold: special"],
    "SCRNSHOT_CLIP": ["Screen clip", "Ctrl+Shift", "+Cmd+4"],
    "XKCD": ["XKCD", "1319 URL"],
    "L_ID_0": ["Layer ID 0"], "L_ID_1": ["Layer ID 1"], "L_ID_2": ["Layer ID 2"],
    "DBLE_ASTR": ["**|**"], "TRPLE_GRAVE": ["```"],
    "TD(TD_COPY_CUT)": ["Copy", "2 taps: cut"],
    "TD(CT_LBP)": ["[ / {", "2 taps: ("], "TD(CT_RBP)": ["] / }", "2 taps: )"],
    "OSM(MOD_HYPR)": ["Hyper", "one-shot"], "OSM(MOD_LSFT)": ["Shift", "one-shot"],
    "SCMD_T(_______)": ["Transparent", "hold Cmd+Shift"],
    "LSFT(KC_MINUS)": ["_"],
}
for number, name in enumerate(["H_ONE", "H_TWO", "H_THREE", "H_FOUR", "H_FIVE"], 1):
    LABELS[name] = ["#" * number, "+ space"]


def label(code):
    if code in LABELS:
        return LABELS[code]
    if re.fullmatch(r"KC_([A-Z0-9]|F\d+)", code):
        return [code[3:]]
    match = re.fullmatch(r"(\w+)\((.*)\)", code)
    if match:
        function, args = match[1], split_args(match[2])
        if function == "LT":
            return label(args[1]) + [f"hold {args[0]}"]
        if function == "TG":
            return [args[0], "toggle"]
        holds = {"ALT_T": "Opt", "CTL_T": "Ctrl", "LGUI_T": "Cmd", "ALL_T": "Hyper"}
        if function in holds:
            return label(args[0]) + [f"hold {holds[function]}"]
        mods = {"LGUI": "Cmd", "LALT": "Opt", "LCTL": "Ctrl", "RCTL": "RCtrl", "LSFT": "Shift"}
        if function in mods:
            return [mods[function] + "+" + label(args[0])[0]]
    raise ValueError(f"Add a label for {code}")


def geometry():
    """Original KLE positions, ordered like QMK's LAYOUT_ergodox arguments."""
    keys = []
    def key(x, y, w=1, h=1, r=0, rx=0, ry=0):
        keys.append((x, y, w, h, r, rx, ry))

    for row in range(4):
        for col, (x, offset) in enumerate(zip([0, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5], [.375, .375, .125, 0, .125, .25, .25])):
            if row == 2 and col == 6:
                continue
            key(x, 2.75 if row == 3 and col == 6 else row + offset,
                w=1.5 if col == 0 else 1, h=1.5 if col == 6 and row in (1, 3) else 1)
    for x, offset in zip([.5, 1.5, 2.5, 3.5, 4.5], [.375, .375, .125, 0, .125]):
        key(x, 4 + offset)
    for x, y, h in [(7.5, 3.25, 1), (8.5, 3.25, 1), (8.5, 4.25, 1), (6.5, 4.25, 2), (7.5, 4.25, 2), (8.5, 5.25, 1)]:
        key(x, y, h=h, r=30, rx=6.5, ry=4.25)
    for row in range(4):
        for col, (x, offset) in enumerate(zip([12, 13, 14, 15, 16, 17, 18], [.25, .25, .125, 0, .125, .375, .375])):
            if row == 2 and col == 0:
                continue
            key(x, 2.75 if row == 3 and col == 0 else row + offset,
                w=1.5 if col == 6 else 1, h=1.5 if col == 0 and row in (1, 3) else 1)
    for x, offset in zip([14, 15, 16, 17, 18], [.125, 0, .125, .375, .375]):
        key(x, 4 + offset)
    for x, y, h in [(10, 3.25, 1), (11, 3.25, 1), (10, 4.25, 1), (10, 5.25, 1), (11, 4.25, 2), (12, 4.25, 2)]:
        key(x, y, h=h, r=-30, rx=13, ry=4.25)
    return keys


def render(name, codes):
    _, title, access = LAYERS[name]
    metrics = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 1, 1))
    metrics.select_font_face("DejaVu Sans")
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" width="1560" height="760" viewBox="0 0 1560 760" role="img" aria-labelledby="title description">
<title id="title">MeagerDox · {escape(title)}</title>
<desc id="description">{escape(access)}. 76 keys from keymap.c. Muted keys are transparent; dark keys are disabled.</desc>
<rect width="1560" height="760" fill="#f3f6fa"/>
<g font-family="DejaVu Sans, sans-serif" fill="#142a40">
<text x="28" y="36" font-size="25" font-weight="bold">MeagerDox / {escape(title)}</text>
<text x="28" y="62" font-size="15">{escape(access)}</text>
<g transform="translate(28 85) scale(76)">''']
    for code, (x, y, w, h, r, rx, ry) in zip(codes, geometry(), strict=True):
        lines = label(code)
        transparent, disabled = code == "_______", code == "XXXXXXX"
        color = "#e0e7ee" if transparent else "#384b5c" if disabled else "#59b5ff"
        face = "#edf2f7" if transparent else "#536879" if disabled else "#a0d9ff"
        ink = "#7b8997" if transparent else "#ffffff" if disabled else "#102e48"
        parts.append(f'<g data-keycode="{escape(code, quote=True)}" transform="rotate({r} {rx} {ry}) translate({x} {y})"><title>{escape(code)}</title>')
        parts.append(f'<rect x=".025" y=".025" width="{w-.05}" height="{h-.05}" rx=".10" fill="{color}" stroke="#52738e" stroke-width=".012"/>')
        parts.append(f'<rect x=".11" y=".10" width="{w-.22}" height="{h-.26}" rx=".09" fill="{face}"/>')
        for i, line in enumerate(lines):
            metrics.set_font_size(100)
            width = metrics.text_extents(line)[2] / 100
            size = min(.20 if i == 0 else .135, (w - .32) / max(width, 1))
            baseline = h / 2 - (len(lines)-1)*.14 + i*.28 + .045
            parts.append(f'<text x="{w/2}" y="{baseline}" text-anchor="middle" font-size="{size}" fill="{ink}">{escape(line)}</text>')
        parts.append('</g>')
    parts.append('''</g>
<text x="28" y="714" font-size="15">Tap label first · hold functions below · “2 taps” = tap dance · Hyper = Ctrl+Opt+Cmd+Shift</text>
<text x="28" y="739" font-size="14" fill="#576b7d">▽ transparent: falls through to active lower layers · Disabled: no action · Geometry adapted from Mat's original KLE layout</text>
</g></svg>
''')
    return "\n".join(parts).encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if committed renders differ from current keymap")
    args = parser.parse_args()
    for name, codes in read_layers().items():
        svg = render(name, codes)
        outputs = {"svg": svg, "png": cairosvg.svg2png(bytestring=svg)}
        for extension, data in outputs.items():
            path = ROOT / "images" / f"{LAYERS[name][0]}.{extension}"
            if args.check:
                if not path.exists() or path.read_bytes() != data:
                    raise SystemExit(f"Stale render: {path.relative_to(ROOT)}")
            else:
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(data)
        print(f"{name}: 76 keys {'checked' if args.check else 'rendered'}")


if __name__ == "__main__":
    main()
